import numpy as np
from scipy.spatial.transform import Rotation as Rot
from datagate import geometry as g

rng = np.random.default_rng(0)

def test_matrix_roundtrip_matches_scipy():
    for _ in range(100):
        q = g.normalize(rng.normal(size=4))
        R = g.to_matrix(q)
        assert np.allclose(R, Rot.from_quat(q).as_matrix(), atol=1e-12)
        assert np.allclose(g.canonical_sign(q), g.canonical_sign(g.from_matrix(R)), atol=1e-9)

def test_composition_equals_matrix_product():
    a, b = g.normalize(rng.normal(size=4)), g.normalize(rng.normal(size=4))
    assert np.allclose(g.to_matrix(g.mul(a, b)), g.to_matrix(a) @ g.to_matrix(b), atol=1e-12)

def test_q_and_minus_q_same_rotation():
    q = g.normalize(rng.normal(size=4))
    assert np.allclose(g.to_matrix(q), g.to_matrix(-q))

def test_order_conversion_roundtrip():
    q = rng.normal(size=4)
    assert np.allclose(g.wxyz_to_xyzw(g.xyzw_to_wxyz(q)), q)

def test_slerp_unit_norm_and_endpoint():
    a, b = g.normalize(rng.normal(size=4)), g.normalize(rng.normal(size=4))
    s0 = g.slerp(a, b, 0.0)
    assert np.allclose(s0, a) or np.allclose(s0, -a)
    assert abs(np.linalg.norm(g.slerp(a, b, 0.37)) - 1) < 1e-12

def test_se3_inverse():
    T = g.se3(g.to_matrix(g.normalize(rng.normal(size=4))), rng.normal(size=3))
    assert np.allclose(T @ g.se3_inv(T), np.eye(4), atol=1e-12)
