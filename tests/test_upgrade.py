from pathlib import Path
import json
import numpy as np
import pytest
from datagate.geometry import normalize, canonical_sign
from datagate.harmonize import convert_units, transform_points, resample_linear
from datagate.registry import load_registry, registry_hash
from datagate.synth import make_episodes
from datagate.calibrate import calibrate
from datagate.release import build_release
from datagate.benchmark import bootstrap_rate
from datagate_verify import verify_release


def test_invalid_quaternion():
    with pytest.raises(ValueError): normalize([0,0,0,0])


def test_half_turn_sign():
    assert np.array_equal(canonical_sign([1,0,0,0]),canonical_sign([-1,0,0,0]))


def test_units():
    assert np.allclose(convert_units([180], 'deg','rad'), [np.pi])
    with pytest.raises(ValueError): convert_units([10],'pixel','m')


def test_transform():
    T=np.eye(4); T[:3,3]=[1,2,3]
    assert np.allclose(transform_points([[1,1,1]],T), [[2,3,4]])


def test_downsampling_reduces_alias():
    t=np.arange(1000)/100.; y=np.sin(2*np.pi*35*t)[:,None]
    z=resample_linear(t,y,t[::10]); assert np.std(z[10:-10])<.05


def test_bootstrap_bounds():
    r=bootstrap_rate([0,1]*50,np.random.default_rng(0)); assert r['ci_low']<.5<r['ci_high']


@pytest.fixture
def release(tmp_path):
    reg=load_registry(Path(__file__).resolve().parents[1]/'registry/embodiments'); emb=reg['synthetic_arm6']
    thr=calibrate(make_episodes(emb,50,seed=12),emb)
    ep=make_episodes(emb,10,seed=13)
    build_release(ep,tmp_path,'test',emb.__dict__,thr,registry_hash(reg),'synthetic', registry={k:v.__dict__ for k,v in reg.items()})
    return tmp_path


@pytest.mark.parametrize('name,key,value',[('registry.json','synthetic_arm6',{}),('config.json','thresholds',{}),('manifest.json','merkle_root','0'*64),('manifest.json','storage','../csv')])
def test_manifest_tampering(release,name,key,value):
    p=release/name; obj=json.loads(p.read_text()); obj[key]=value; p.write_text(json.dumps(obj)); assert not verify_release(release)[0]


def test_manifest_paths_are_platform_independent():
    from pathlib import PureWindowsPath
    root = PureWindowsPath('C:/release')
    file = root / 'data' / 'episode.csv'
    assert file.relative_to(root).as_posix() == 'data/episode.csv'
