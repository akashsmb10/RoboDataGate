"""Unit, rotation-convention and sampling-rate harmonization."""
import numpy as np
from . import geometry as g


def deg_to_rad(x):
    return np.deg2rad(x)


def mm_to_m(x):
    return np.asarray(x, float) / 1000.0


def resample_linear(t, x, new_t):
    """Linear resampling with a low-pass filter on a uniform source grid before downsampling."""
    x = np.asarray(x, float)
    t, new_t = np.asarray(t,float), np.asarray(new_t,float)
    if len(t)<2 or len(new_t)<2 or np.any(np.diff(t)<=0) or np.any(np.diff(new_t)<=0) or new_t[0]<t[0] or new_t[-1]>t[-1]: raise ValueError("invalid time grids")
    if not np.isfinite(x).all(): raise ValueError("nonfinite samples")
    source_dt = np.median(np.diff(t)); target_dt = np.median(np.diff(new_t))
    if target_dt > source_dt * 1.01:
        from scipy.signal import butter, sosfiltfilt
        uniform = np.linspace(t[0], t[-1], len(t))
        x = np.column_stack([np.interp(uniform,t,c) for c in x.T]); t=uniform
        sos=butter(4, min(.99,.8*np.median(np.diff(t))/target_dt),output="sos")
        x=sosfiltfilt(sos,x,axis=0)
    return np.column_stack([np.interp(new_t, t, x[:, j]) for j in range(x.shape[1])])


def resample_quat(t, q, new_t):
    """SLERP resampling of a quaternion trajectory (xyzw)."""
    q = g.normalize(q)
    out = np.empty((len(new_t), 4))
    for n, tt in enumerate(new_t):
        i = int(np.clip(np.searchsorted(t, tt) - 1, 0, len(t) - 2))
        u = (tt - t[i]) / (t[i + 1] - t[i])
        out[n] = g.slerp(q[i], q[i + 1], float(np.clip(u, 0, 1)))
    return out


def convert_units(values, source, target):
    """Explicit compatible conversions; never guess pixel or normalized units."""
    groups = [{"rad":1.,"deg":np.pi/180}, {"m":1.,"cm":.01,"mm":.001}, {"s":1.,"ms":.001,"ns":1e-9}]
    if source == target: return np.asarray(values,float)
    for group in groups:
        if source in group and target in group: return np.asarray(values,float)*group[source]/group[target]
    raise ValueError(f"incompatible units: {source} -> {target}")


def transform_points(points, transform):
    """Apply a known source-to-target SE(3) transform to row-vector points."""
    T=np.asarray(transform,float); R=T[:3,:3]
    if T.shape!=(4,4) or not np.allclose(T[3],[0,0,0,1]) or not np.allclose(R.T@R,np.eye(3)) or not np.isclose(np.linalg.det(R),1):
        raise ValueError("invalid rigid transform")
    return np.asarray(points,float)@R.T+T[:3,3]
