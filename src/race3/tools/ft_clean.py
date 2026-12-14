import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
p = np.array(Image.open(sys.argv[1])); RES = 0.05
lab, n = ndi.label(p >= 250)
sizes = ndi.sum(lab > 0, lab, range(1, n + 1))
main = lab == 1 + int(np.argmax(sizes))
print('free blobs', n, 'largest', int(sizes.max()), 'next', sorted(sizes)[-3:-1])
holes, m = ndi.label(~main)
edge = set(np.unique(np.concatenate([holes[0], holes[-1], holes[:, 0], holes[:, -1]])))
inner = [(i, int((holes == i).sum())) for i in range(1, m + 1) if i not in edge]
print('enclosed holes (id, px):', sorted(inner, key=lambda t: -t[1])[:6])
d = ndi.distance_transform_edt(main) * RES
print('track half-width: median %.2f, max %.2f m' % (np.median(d[main]), d.max()))
hole = holes == max(inner, key=lambda t: t[1])[0]
viz = np.stack([np.where(main, 255, 60)] * 3, -1).astype(np.uint8); viz[hole] = [230, 80, 80]
Image.fromarray(viz).save(sys.argv[2])
np.savez_compressed(sys.argv[3], free=main, hole=hole)
