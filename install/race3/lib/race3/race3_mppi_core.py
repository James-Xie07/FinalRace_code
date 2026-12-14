"""Multi-modal MPPI for racing among moving opponents (JAX).

State  z = [x, y, yaw, v, steer]   (rear axle, map frame)
Input  u = [accel, steer_rate]     sampling the steering *rate* keeps every rollout smooth

Each cycle samples several groups of control sequences:
  group 0       : around last cycle's solution (warm start)
  groups 1..G   : around closed-loop pure-pursuit "guides" that follow the raceline at a lateral
                  offset (left / centre / right) and a speed scale (race / follow), plus one braking guide.
MPPI weights are computed inside each group and the best group wins. Averaging inside one group
never blends "pass left" with "pass right", which plain MPPI does (and then drives into the car).

Cost per step: progress along the raceline (reward), raceline offset, speed above the raceline speed,
lateral acceleration over the limit, wall clearance, clearance to every opponent's *predicted* pose at
that same time, and control effort. Collisions add a large constant.
"""
from dataclasses import dataclass
from functools import partial

import jax
import jax.numpy as jnp
import numpy as np

from race3_common import CIRCLE_OFFSETS, CIRCLE_RADIUS, WHEELBASE


@dataclass(frozen=True)
class MPPIParams:
    H: int = 22                 # horizon steps
    DT: float = 0.10            # step [s] (= control period)
    K_GROUP: int = 80           # samples per group
    GUIDE_OFFSETS: tuple = (-0.7, -0.35, 0.0, 0.35, 0.7)
    GUIDE_SPEEDS: tuple = (1.0, 0.6)
    LAMBDA: float = 3.0
    NOISE_ACCEL: float = 1.5    # [m/s^2]
    NOISE_SRATE: float = 1.2    # [rad/s]
    NOISE_SMOOTH: int = 3       # moving-average length applied to the noise (time correlation)
    MAX_STEER: float = 0.4189
    MAX_SRATE: float = 3.2
    MAX_ACCEL: float = 5.0
    MAX_BRAKE: float = 5.0
    MAX_SPEED: float = 7.0
    A_LAT: float = 4.0          # lateral acceleration limit used in the cost [m/s^2]
    W_PROGRESS: float = 10.0
    W_OFFSET: float = 0.3
    W_VREF: float = 4.0
    W_ALAT: float = 3.0
    W_WALL: float = 300.0
    W_OPP: float = 100.0
    W_CRASH: float = 2000.0
    W_ACCEL: float = 0.02
    W_SRATE: float = 0.05
    WALL_MARGIN: float = 0.08   # circle radius + this to a wall cell centre = crash
    WALL_PREF: float = 0.20     # soft clearance beyond the margin
    WALL_VGAIN: float = 0.01    # the soft clearance grows by this per m/s of speed [s]
    D_SOFT: float = 1.2         # |offset from raceline| beyond this is penalised ...
    D_MAX: float = 1.6          # ... and beyond this counts as off track (a crash): the raceline s lookup
                                #     is only unambiguous near the raceline
    OPP_MARGIN: float = 0.15    # extra gap to an opponent's body = crash ...
    OPP_GROW: float = 0.08      # ... growing by this per second of prediction (uncertainty)
    OPP_PREF: float = 0.10      # soft clearance beyond the margin
    # ---- overtaking strategy: pass only in zones where it can be completed
    PASS_WIDTH: float = 1.5     # a pass zone needs this corridor width ...
    PASS_KAPPA: float = 0.4     # ... and at most this curvature [1/m] ...
    PASS_VMIN: float = 0.0      # ... and a raceline speed of at least this ...
    PASS_END_TRIM: float = 12.0 # the last this many metres of a zone (braking into the next corner) are cut off
    PASS_LOOK: float = 5.0      # ... over the next this many metres ...
    PASS_MIN_LEN: float = 3.0   # ... and must be at least this long [m]
    PREP_LEN: float = 5.0       # the stretch before a zone where we set up the pass [m]
    PREP_GAP: float = 0.0       # extra following gap there [m] (0: on this short straight we must exit close behind)
    W_PASS: float = 15.0        # reward per opponent passed within the horizon, only inside a pass zone
    PASS_RANGE: float = 8.0     # ... counting opponents up to this far ahead [m]
    W_SIDE: float = 10.0        # outside pass zones: cost per step spent alongside an opponent
    W_TERM: float = 5.0         # terminal reward for speed at the horizon end (capped at the raceline speed)
    W_HEAD: float = 40.0        # following-distance cost ...
    HEAD_D0: float = 0.80       # ... gap at standstill [m, body centres; car length 0.58]
    HEAD_T: float = 0.30        # ... plus this time headway [s]
    HEAD_LANE: float = 0.50     # ... for opponents this close sideways [m]
    WARM_BONUS: float = 3.0     # hysteresis: keep the current mode unless another is clearly better
    PP_GAIN_LD: float = 0.25    # guide pure pursuit: lookahead = clip(0.6 + gain * v, 0.8, 2.5)
    PP_KV: float = 3.0          # guide speed P-gain [1/s]
    GUIDE_LANE: float = 0.55    # guide gap keeper: an opponent this close sideways is in my lane [m]
    GUIDE_GAP: float = 0.9      # ... keep this far behind it (body centres) [m]


class MPPI:
    def __init__(self, params, raceline, grid, max_opps=6):
        self.p = params
        self.max_opps = max_opps
        self.n_guides = len(params.GUIDE_OFFSETS) * len(params.GUIDE_SPEEDS) + 1
        self.n_groups = 1 + self.n_guides
        g_off, g_spd = np.meshgrid(params.GUIDE_OFFSETS, params.GUIDE_SPEEDS, indexing='ij')
        self.guide_off = jnp.asarray(np.r_[g_off.ravel(), 0.0], jnp.float32)
        self.guide_spd = jnp.asarray(np.r_[g_spd.ravel(), 0.0], jnp.float32)   # 0 = braking guide
        # track data
        self.L = float(raceline.length)
        self.rl_ds = float(raceline.ds)
        self.rl_xy = jnp.asarray(raceline.xy, jnp.float32)
        self.rl_nrm = jnp.asarray(raceline.normal, jnp.float32)
        self.rl_v = jnp.asarray(raceline.speed, jnp.float32)
        self.rl_dr = jnp.asarray(grid.d_right, jnp.float32)
        self.rl_dl = jnp.asarray(grid.d_left, jnp.float32)
        self.g_wall = jnp.asarray(grid.wall, jnp.float32)
        self.g_s = jnp.asarray(grid.s, jnp.float32)
        self.g_d = jnp.asarray(grid.d, jnp.float32)
        self.g_org = (grid.ox, grid.oy, grid.res)
        self.zone, self.prep = pass_zones(raceline, grid, params)
        self.rl_zone = jnp.asarray(self.zone, jnp.float32)
        self.rl_prep = jnp.asarray(self.prep, jnp.float32)
        self.U = jnp.zeros((params.H, 2), jnp.float32)
        self.key = jax.random.PRNGKey(0)
        self._solve = jax.jit(self._solve_impl)

    # ---------------------------------------------------------------- lookups
    def _rc(self, x, y):
        ox, oy, res = self.g_org
        return (y - oy) / res - 0.5, (x - ox) / res - 0.5

    def _bilinear(self, grid, x, y):
        r, c = self._rc(x, y)
        return jax.scipy.ndimage.map_coordinates(grid, [r, c], order=1, mode='constant', cval=0.0)

    def _nearest(self, grid, x, y):
        r, c = self._rc(x, y)
        r = jnp.clip(jnp.round(r).astype(jnp.int32), 0, grid.shape[0] - 1)
        c = jnp.clip(jnp.round(c).astype(jnp.int32), 0, grid.shape[1] - 1)
        return grid[r, c]

    def _rl_index(self, s):
        return jnp.round(s / self.rl_ds).astype(jnp.int32) % self.rl_xy.shape[0]

    # ---------------------------------------------------------------- model
    def _step(self, z, u):
        p = self.p
        x, y, yaw, v, st = z[..., 0], z[..., 1], z[..., 2], z[..., 3], z[..., 4]
        a = jnp.clip(u[..., 0], -p.MAX_BRAKE, p.MAX_ACCEL)
        sr = jnp.clip(u[..., 1], -p.MAX_SRATE, p.MAX_SRATE)
        st2 = jnp.clip(st + sr * p.DT, -p.MAX_STEER, p.MAX_STEER)
        v2 = jnp.clip(v + a * p.DT, 0.0, p.MAX_SPEED)
        vm = 0.5 * (v + v2)
        yaw_m = yaw + 0.5 * p.DT * vm * jnp.tan(st2) / WHEELBASE
        return jnp.stack((x + p.DT * vm * jnp.cos(yaw_m), y + p.DT * vm * jnp.sin(yaw_m),
                          yaw + p.DT * vm * jnp.tan(st2) / WHEELBASE, v2, st2), -1)

    def _rollout(self, z0, U):
        """U (..., H, 2) -> states (..., H+1, 5)."""
        def f(z, u):
            z2 = self._step(z, u)
            return z2, z2
        zb = jnp.broadcast_to(z0, U.shape[:-2] + (5,))
        _, zs = jax.lax.scan(f, zb, jnp.moveaxis(U, -2, 0))
        return jnp.concatenate((zb[None], zs), 0).swapaxes(0, -2) if U.ndim > 2 else jnp.concatenate((zb[None], zs), 0)

    def _guides(self, z0, opp):
        """Closed-loop pure pursuit to (offset, speed-scale) targets -> control sequences (G, H, 2).

        Each guide also keeps a gap to any predicted opponent that is ahead *in its lane*, so the
        passing guides move over first and accelerate once they are laterally clear.
        """
        p = self.p
        G = self.n_guides

        def f(z, k):
            x, y, yaw, v, st = z[:, 0], z[:, 1], z[:, 2], z[:, 3], z[:, 4]
            s = self._nearest(self.g_s, x, y)
            ld = jnp.clip(0.6 + p.PP_GAIN_LD * v, 0.8, 2.5)
            i = self._rl_index(s + ld)
            off = jnp.clip(self.guide_off, self.rl_dr[i] + 0.1, self.rl_dl[i] - 0.1)
            tx = self.rl_xy[i, 0] + self.rl_nrm[i, 0] * off
            ty = self.rl_xy[i, 1] + self.rl_nrm[i, 1] * off
            alpha = jnp.arctan2(ty - y, tx - x) - yaw
            dist = jnp.maximum(jnp.hypot(tx - x, ty - y), 0.3)
            st_t = jnp.arctan(2 * WHEELBASE * jnp.sin(alpha) / dist)
            sr = jnp.clip((st_t - st) / p.DT, -p.MAX_SRATE, p.MAX_SRATE)
            v_t = self.rl_v[self._rl_index(s)] * self.guide_spd
            # gap keeping against predicted opponents (body centres, middle circle)
            oc, on = opp[:, k, 1], opp[:, k + 1, 1]                                  # (NO, 2)
            ov = jnp.hypot(on[:, 0] - oc[:, 0], on[:, 1] - oc[:, 1]) / p.DT         # (NO,)
            ex = x + 0.165 * jnp.cos(yaw)
            ey = y + 0.165 * jnp.sin(yaw)
            rx, ry = oc[None, :, 0] - ex[:, None], oc[None, :, 1] - ey[:, None]       # (G, NO)
            lon = rx * jnp.cos(yaw)[:, None] + ry * jnp.sin(yaw)[:, None]
            lat = -rx * jnp.sin(yaw)[:, None] + ry * jnp.cos(yaw)[:, None]
            blocking = (lon > -0.2) & (lon < 3.0) & (jnp.abs(lat) < p.GUIDE_LANE)
            v_follow = jnp.where(blocking, ov[None, :] + 1.5 * (lon - p.HEAD_D0 - p.HEAD_T * v[:, None]), 1e3)
            v_t = jnp.minimum(v_t, jnp.maximum(jnp.min(v_follow, 1), 0.0))
            a = jnp.where(self.guide_spd > 0, jnp.clip(p.PP_KV * (v_t - v), -p.MAX_BRAKE, p.MAX_ACCEL), -p.MAX_BRAKE)
            u = jnp.stack((a, sr), -1)
            return self._step(z, u), u

        _, U = jax.lax.scan(f, jnp.broadcast_to(z0, (G, 5)), jnp.arange(p.H))
        return U.swapaxes(0, 1)

    # ---------------------------------------------------------------- cost
    def _cost(self, Z, U, opp, steer0):
        """Z (K, H+1, 5), U (K, H, 2), opp circles (NO, H+1, 3, 2) -> cost (K,), crash step mask (K, H)."""
        p = self.p
        z = Z[:, 1:]
        x, y, yaw, v, st = z[..., 0], z[..., 1], z[..., 2], z[..., 3], z[..., 4]
        cx = x[..., None] + CIRCLE_OFFSETS * jnp.cos(yaw)[..., None]          # (K, H, 3)
        cy = y[..., None] + CIRCLE_OFFSETS * jnp.sin(yaw)[..., None]
        wall = jnp.min(self._bilinear(self.g_wall, cx, cy), -1)
        crash_wall = wall < CIRCLE_RADIUS + p.WALL_MARGIN
        c_wall = jnp.maximum(CIRCLE_RADIUS + p.WALL_MARGIN + p.WALL_PREF + p.WALL_VGAIN * z[..., 3] - wall, 0.0) ** 2

        t = (jnp.arange(p.H) + 1) * p.DT
        oc = opp[:, 1:]                                                          # (NO, H, 3, 2)
        dx = cx[:, None, :, :, None] - oc[None, :, :, None, :, 0]                # (K, NO, H, 3, 3)
        dy = cy[:, None, :, :, None] - oc[None, :, :, None, :, 1]
        dmin = jnp.min(jnp.sqrt(dx * dx + dy * dy), axis=(-1, -2))              # (K, NO, H)
        need = 2 * CIRCLE_RADIUS + p.OPP_MARGIN + p.OPP_GROW * t
        crash_opp = jnp.any(dmin < need, axis=1)
        c_opp = jnp.sum(jnp.maximum(need + p.OPP_PREF - dmin, 0.0) ** 2, axis=1)

        s = self._nearest(self.g_s, Z[..., 0], Z[..., 1])                       # (K, H+1)
        zone_k = self.rl_zone[self._rl_index(s[:, 1:])]                          # (K, H) pass zone along the rollout
        prep0 = self.rl_prep[self._rl_index(s[:, 0])]                           # (K,)  setting up a pass now?
        zone0 = self.rl_zone[self._rl_index(s[:, 0])]

        # following distance: an opponent ahead in my lane must stay HEAD_D0 + HEAD_T * v away (body centres)
        ecx, ecy = cx[..., 1], cy[..., 1]                                        # (K, H) body centres
        orx = oc[None, :, :, 1, 0] - ecx[:, None]                                # (K, NO, H)
        ory = oc[None, :, :, 1, 1] - ecy[:, None]
        cyw, syw = jnp.cos(yaw)[:, None], jnp.sin(yaw)[:, None]
        lon = orx * cyw + ory * syw
        lat = -orx * syw + ory * cyw
        in_lane = (lon > 0.0) & (jnp.abs(lat) < p.HEAD_LANE)
        gap = p.HEAD_D0 + p.PREP_GAP * prep0[:, None, None] + p.HEAD_T * v[:, None]
        c_head = jnp.sum(jnp.where(in_lane, jnp.maximum(gap - lon, 0.0) ** 2, 0.0), 1)
        # outside pass zones do not run side by side (no forced passes in the twisty sections)
        alongside = (jnp.abs(lon) < 0.7) & (jnp.abs(lat) < 1.0)
        c_side = jnp.sum(jnp.where(alongside, 1.0, 0.0), 1) * (1.0 - zone_k)
        ds = jnp.diff(s, axis=1)
        ds = (ds + 0.5 * self.L) % self.L - 0.5 * self.L
        ds = jnp.clip(ds, -0.5, p.MAX_SPEED * p.DT * 1.5)
        d = self._nearest(self.g_d, x, y)
        vref = self.rl_v[self._rl_index(s[:, 1:])]
        alat = v * v * jnp.tan(st) / WHEELBASE

        offtrack = jnp.abs(d) > p.D_MAX
        c_off = jnp.maximum(jnp.abs(d) - p.D_SOFT, 0.0) ** 2
        # positions gained: opponents ahead now (within PASS_RANGE) that are behind at the horizon end
        so = self._nearest(self.g_s, opp[:, :, 1, 0], opp[:, :, 1, 1])               # (NO, H+1) body centres
        se = self._nearest(self.g_s, Z[:, :, 0] + 0.165 * jnp.cos(Z[:, :, 2]), Z[:, :, 1] + 0.165 * jnp.sin(Z[:, :, 2]))
        rel0 = (so[None, :, 0] - se[:, None, 0] + 0.5 * self.L) % self.L - 0.5 * self.L   # (K, NO) >0: opponent ahead
        relH = (so[None, :, -1] - se[:, None, -1] + 0.5 * self.L) % self.L - 0.5 * self.L
        target = (rel0 > -0.3) & (rel0 < p.PASS_RANGE) & (opp[None, :, 0, 1, 0] < 1e2)
        # a pass only counts if it is completed while still inside the zone
        gained = jnp.sum(jnp.where(target, jax.nn.sigmoid(-relH / 0.25), 0.0), 1) * zone0 * zone_k[:, -1]
        v_term = jnp.minimum(v[:, -1], vref[:, -1])
        crash = crash_wall | crash_opp | offtrack
        cost = (-p.W_PROGRESS * jnp.sum(ds, 1)
                - p.W_PASS * gained
                - p.W_TERM * v_term
                + p.W_SIDE * jnp.sum(c_side, 1)
                + p.W_OFFSET * jnp.sum(d * d, 1)
                + p.W_VREF * jnp.sum(jnp.maximum(v - vref, 0.0) ** 2, 1)
                + p.W_ALAT * jnp.sum(jnp.maximum(jnp.abs(alat) - p.A_LAT, 0.0) ** 2, 1)
                + p.W_WALL * jnp.sum(c_wall, 1)
                + p.W_WALL * jnp.sum(c_off, 1)
                + p.W_OPP * jnp.sum(c_opp, 1)
                + p.W_HEAD * jnp.sum(c_head, 1)
                + p.W_CRASH * jnp.sum(crash, 1)
                + p.W_ACCEL * jnp.sum(U[..., 0] ** 2, 1)
                + p.W_SRATE * jnp.sum(U[..., 1] ** 2, 1))
        return cost, crash

    # ---------------------------------------------------------------- one MPPI cycle
    def _solve_impl(self, key, z0, U_warm, opp):
        p = self.p
        G1, Kg = self.n_groups, p.K_GROUP
        means = jnp.concatenate((U_warm[None], self._guides(z0, opp)), 0)            # (G1, H, 2)
        noise = jax.random.normal(key, (G1, Kg, p.H, 2))
        if p.NOISE_SMOOTH > 1:
            kern = jnp.ones(p.NOISE_SMOOTH) / jnp.sqrt(p.NOISE_SMOOTH)
            noise = jax.vmap(jax.vmap(jax.vmap(lambda n: jnp.convolve(n, kern, mode='same'), in_axes=1, out_axes=1)))(noise)
        noise = noise * jnp.array([p.NOISE_ACCEL, p.NOISE_SRATE])
        noise = noise.at[:, 0].set(0.0)                                          # sample 0 = the mean itself
        U = means[:, None] + noise
        U = U.at[..., 0].set(jnp.clip(U[..., 0], -p.MAX_BRAKE, p.MAX_ACCEL))
        U = U.at[..., 1].set(jnp.clip(U[..., 1], -p.MAX_SRATE, p.MAX_SRATE))
        Uf = U.reshape(G1 * Kg, p.H, 2)
        Z = self._rollout(z0, Uf)
        cost, crash = self._cost(Z, Uf, opp, z0[4])
        cost = cost.reshape(G1, Kg)
        cmin = jnp.min(cost, 1)
        w = jax.nn.softmax(-(cost - cmin[:, None]) / p.LAMBDA, axis=1)
        mean_cost = jnp.sum(w * cost, 1)
        score = mean_cost.at[0].add(-p.WARM_BONUS)
        g = jnp.argmin(score)
        U_new = jnp.sum(w[g][:, None, None] * U[g], 0)
        Z_new = self._rollout(z0, U_new)
        c_new, crash_new = self._cost(Z_new[None], U_new[None], opp, z0[4])
        # if the averaged sequence is worse than the best single sample of that group, take the sample
        best = jnp.argmin(cost[g])
        use_best = c_new[0] > cost[g, best]
        U_out = jnp.where(use_best, U[g, best], U_new)
        Z_out = jnp.where(use_best, Z.reshape(G1, Kg, p.H + 1, 5)[g, best], Z_new)
        crash_out = jnp.where(use_best, crash.reshape(G1, Kg, p.H)[g, best], crash_new[0])
        return dict(U=U_out, Z=Z_out, group=g, cost=jnp.minimum(c_new[0], cost[g, best]),
                    group_cost=score, crash=crash_out, Zs=Z.reshape(G1, Kg, p.H + 1, 5)[:, :4])

    def solve(self, z0, opp_circles):
        """z0 = [x, y, yaw, v, steer]; opp_circles (max_opps, H+1, 3, 2). Returns dict of numpy arrays."""
        self.key, sub = jax.random.split(self.key)
        U_warm = jnp.concatenate((self.U[1:], self.U[-1:]), 0)
        out = self._solve(sub, jnp.asarray(z0, jnp.float32), U_warm, jnp.asarray(opp_circles, jnp.float32))
        self.U = out['U']
        return jax.tree_util.tree_map(np.asarray, out)

    def reset(self):
        self.U = jnp.zeros_like(self.U)


def pass_zones(raceline, grid, p):
    """Per raceline point: zone = 1 where a pass can be completed (wide and straight enough for the
    next PASS_LOOK m, segment at least PASS_MIN_LEN long); prep = 1 in the PREP_LEN m before a zone."""
    n, ds = raceline.n, raceline.ds
    ok = (((grid.d_left - grid.d_right) >= p.PASS_WIDTH) & (np.abs(raceline.kappa) <= p.PASS_KAPPA)
          & (raceline.speed >= p.PASS_VMIN))
    look = max(1, int(p.PASS_LOOK / ds))
    csum = np.cumsum(np.r_[ok, ok].astype(float))
    ahead = (csum[np.arange(n) + look] - csum[np.arange(n)]) / look
    zone = ahead >= 0.95
    # drop short zones
    if zone.all() or not zone.any():
        out = zone.astype(float)
    else:
        out = zone.copy()
        start = int(np.argmin(zone))                       # begin the scan in a non-zone point
        i = 0
        while i < n:
            j = (start + i) % n
            if zone[j]:
                k = i
                while k < n and zone[(start + k) % n]:
                    k += 1
                if (k - i) * ds < p.PASS_MIN_LEN:
                    out[(start + np.arange(i, k)) % n] = False
                i = k
            else:
                i += 1
        out = out.astype(float)
    trim = int(p.PASS_END_TRIM / ds)
    if trim and 0 < out.sum() < n:
        ends = np.nonzero((out > 0) & (np.roll(out, -1) == 0))[0]
        for e in ends:
            out[(e - np.arange(trim)) % n] = 0.0
    prep = np.zeros(n)
    m = max(1, int(p.PREP_LEN / ds))
    for j in np.nonzero((out > 0) & (np.roll(out, 1) == 0))[0]:
        prep[(j - np.arange(1, m + 1)) % n] = 1.0
    prep[out > 0] = 0.0
    return out, prep


def opponent_circles(pred_xy, pred_yaw, max_opps, H1, far=1e3):
    """pred_xy (N, H+1, 2), pred_yaw (N, H+1) of predicted opponent rear axles -> circles (max_opps, H+1, 3, 2)."""
    out = np.full((max_opps, H1, 3, 2), far, np.float32)
    n = min(len(pred_xy), max_opps)
    if n:
        c, s = np.cos(pred_yaw[:n]), np.sin(pred_yaw[:n])
        out[:n, :, :, 0] = pred_xy[:n, :, None, 0] + CIRCLE_OFFSETS * c[..., None]
        out[:n, :, :, 1] = pred_xy[:n, :, None, 1] + CIRCLE_OFFSETS * s[..., None]
    return out
