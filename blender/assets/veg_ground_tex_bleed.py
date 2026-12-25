"""Colour bleed under alpha, shared by the leaf atlas and sprite atlases."""
import numpy as np
def bleed(rgb, w):
    lv = [(rgb * w, w)]
    while lv[-1][0].shape[0] > 4 and lv[-1][0].shape[1] > 4: c, m = lv[-1]; h, wd = c.shape[0] // 2, c.shape[1] // 2; lv.append((c[:h * 2, :wd * 2].reshape(h, 2, wd, 2, 3).sum((1, 3)), m[:h * 2, :wd * 2].reshape(h, 2, wd, 2, 1).sum((1, 3))))
    f = lv[-1][0] / np.maximum(lv[-1][1], 1e-3)
    for c, m in lv[-2::-1]: up = f.repeat(2, 0).repeat(2, 1)[:c.shape[0], :c.shape[1]]; f = np.where(m > 0, c / np.maximum(m, 1e-3), up)
    return f
