from pathlib import Path
import sys

import numpy as np
from vuer_env import make

with make("example/yam-table-v0", root=Path(sys.argv[1])) as env:
    obs, info = env.reset(seed=42)
    assert obs["actor"].shape == (29,)
    obs, reward, terminated, truncated, info = env.step(np.zeros(7, dtype=np.float32))
    print("YAM reset and step passed", obs["actor"].shape)
