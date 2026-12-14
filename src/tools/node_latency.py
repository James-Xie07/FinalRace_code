"""Per-topic rate, gaps and age (receive time - header stamp) while the car drives.  usage: python3 node_latency.py BAG_DIR"""
import struct, sys
import numpy as np, rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

bag = sys.argv[1]
r = rosbag2_py.SequentialReader()
r.open(rosbag2_py.StorageOptions(uri=bag, storage_id='mcap'), rosbag2_py.ConverterOptions('', ''))
types = {t.name: t.type for t in r.get_all_topics_and_types()}
Ack = get_message('ackermann_msgs/msg/AckermannDriveStamped')
rec, stamp, ack = {}, {}, []
while r.has_next():
    k, data, t = r.read_next(); t *= 1e-9
    rec.setdefault(k, []).append(t)
    if len(data) >= 12:  # stamped messages start with Header: int32 sec, uint32 nanosec (after the 4-byte CDR header)
        s, ns = struct.unpack_from('<iI', data, 4)
        stamp.setdefault(k, []).append(s + ns * 1e-9)
    if k == '/ackermann_cmd':
        ack.append((t, deserialize_message(data, Ack).drive.speed))
ack = np.array(ack)
moving = ack[ack[:, 1] > 0.5, 0] if len(ack) else ack
if not len(moving):
    sys.exit('no driving in this bag (/ackermann_cmd never above 0.5 m/s), nothing to report')
t0, t1 = moving.min(), moving.max()
print(f'== {bag}\ndriving window {t1 - t0:.0f} s\n')
TARGET_MAX_GAP = {'/pf/pose/odom': 0.060, '/perception/obstacles': 0.130, '/state_machine/state': 0.100}  # 12-05 targets [s]
print(f'{"topic":34s} {"Hz":>6s} {"dt p99":>8s} {"dt max":>8s} {"gaps>3x":>8s} {"age p50":>8s} {"age p95":>8s} {"age max":>8s}')
for k in sorted(rec):
    t = np.array(rec[k]); sel = (t >= t0) & (t <= t1)
    if sel.sum() < 5: continue
    tt = t[sel]; dt = np.diff(tt); med = np.median(dt)
    mark = '' if k not in TARGET_MAX_GAP else (' OK' if dt.max() <= TARGET_MAX_GAP[k] else ' SLOW')
    row = f'{k:29s}{mark:5s} {1 / med:6.1f} {np.percentile(dt, 99) * 1e3:7.0f}ms {dt.max() * 1e3:7.0f}ms {(dt > 3 * med).sum():8d}'
    if k in stamp and len(stamp[k]) == len(t):
        age = (t - np.array(stamp[k]))[sel]
        if np.median(np.abs(age)) < 5:  # header stamp is real (not a String etc.)
            row += f' {np.median(age) * 1e3:7.0f}ms {np.percentile(age, 95) * 1e3:7.0f}ms {age.max() * 1e3:7.0f}ms'
    print(row)

print('(/ackermann_cmd gaps also count joystick periods; autonomous-only it was fine on 12-05)')
# how old is the pose the controller acts on: for each /drive, time since the newest /pf/pose/odom arrived
if '/drive' in rec and '/pf/pose/odom' in rec:
    d = np.array(rec['/drive']); p = np.array(rec['/pf/pose/odom'])
    d = d[(d >= t0) & (d <= t1)]
    i = np.searchsorted(p, d) - 1; ok = i >= 0
    wait = d[ok] - p[i[ok]]
    ps = np.array(stamp['/pf/pose/odom'])
    pf_age = d[ok] - ps[i[ok]]  # includes pf compute delay after the odom it is stamped with
    print(f'\npose age when /drive is published: p50 {np.median(pf_age)*1e3:.0f} ms  p95 {np.percentile(pf_age,95)*1e3:.0f} ms  max {pf_age.max()*1e3:.0f} ms')
if '/scan' in rec and '/perception/obstacles' in rec:
    s = np.array(stamp['/scan']); o = np.array(rec['/perception/obstacles']); o = o[(o >= t0) & (o <= t1)]
    j = np.searchsorted(s, o) - 1; ok = j >= 0
    print(f'scan age when /perception/obstacles is published: p50 {np.median(o[ok]-s[j[ok]])*1e3:.0f} ms  p95 {np.percentile(o[ok]-s[j[ok]],95)*1e3:.0f} ms')
