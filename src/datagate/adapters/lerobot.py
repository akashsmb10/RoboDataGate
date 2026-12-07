"""Read a local, pinned LeRobot v3 snapshot; mapping and units must be supplied explicitly."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from ..schema import Episode
from ..harmonize import convert_units


def load_local_snapshot(root, embodiment, indices, units, revision, max_episodes=None):
    """Joint-state subset only. No video/action interpretation or guessed metadata."""
    root=Path(root)
    if not revision or len(revision)!=40 or any(c not in '0123456789abcdef' for c in revision): raise ValueError("supply pinned commit SHA")
    info=json.loads((root/'meta/info.json').read_text())
    if not str(info.get('codebase_version','')).startswith('v3'): raise ValueError('expected LeRobot v3')
    dim=info['features']['observation.state']['shape'][0]
    if len(indices)!=embodiment.n_joints or len(set(indices))!=len(indices) or any(i<0 or i>=dim for i in indices) or len(units)!=len(indices): raise ValueError('invalid explicit mapping')
    if not np.isclose(float(info['fps']),embodiment.control_hz): raise ValueError('registry fps mismatch')
    files=sorted((root/'data').rglob('*.parquet'))
    if not files: raise ValueError('no local parquet files')
    df=pd.concat([pd.read_parquet(f,columns=['episode_index','frame_index','timestamp','observation.state']) for f in files],ignore_index=True)
    out=[]
    for eid, rows in df.groupby('episode_index',sort=True):
        rows=rows.sort_values('frame_index'); t=rows.timestamp.to_numpy(float)
        if rows.frame_index.duplicated().any(): raise ValueError('duplicate frame index')
        x=np.stack(rows['observation.state'].to_numpy())[:,indices]
        q=np.column_stack([convert_units(x[:,i],u,'rad') for i,u in enumerate(units)])
        out.append(Episode(f'{embodiment.embodiment_id}_{eid}',embodiment.embodiment_id,t-t[0],q,revision))
        if max_episodes is not None and len(out)>=max_episodes: break
    return out
