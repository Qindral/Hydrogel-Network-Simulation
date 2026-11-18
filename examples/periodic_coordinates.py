"""Synthetic periodic-coordinate example: no private data and no result files."""
import numpy as np
from hydrosim.network import wrap
from hydrosim import config as C


def main():
    box = np.repeat(float(C.CUBE_L_NM), 3)
    point = box + box / 2
    print("box (nm):", box)
    print("wrapped point (nm):", wrap(point, box))
    np.testing.assert_allclose(wrap(point, box), box / 2)


if __name__ == "__main__":
    main()
