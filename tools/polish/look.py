import cv2, numpy as np, sys, glob, os, json
def look(path):
    im = cv2.resize(cv2.imread(path), (960, 540), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float)
    L = lab[..., 0] / 2.55; C = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
    return [np.median(L), (L < 25).mean() * 100, C.mean(), L[430:530, 60:420].mean()]   # middle lightness, dark share %, colour strength, road lightness
if __name__ == '__main__':
    for a in sys.argv[1:]:
        v = np.median([look(f) for f in (sorted(glob.glob(a + '/*.jpg')) if os.path.isdir(a) else [a])], axis=0)
        print(f'{os.path.basename(a):26s} middle {v[0]:5.1f}  dark {v[1]:5.1f}%  colour {v[2]:5.1f}  road {v[3]:5.1f}')
