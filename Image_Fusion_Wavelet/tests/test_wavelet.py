import unittest

import numpy as np

from main import dwt2, idwt2


class HaarTransformTests(unittest.TestCase):
    def test_forward_inverse_reconstruction(self):
        rng = np.random.default_rng(42)
        for shape in ((8, 8), (16, 24), (32, 40)):
            with self.subTest(shape=shape):
                source = rng.normal(size=shape)
                approximation, details = dwt2(source, levels=2)
                reconstructed = idwt2(approximation, details)
                np.testing.assert_allclose(reconstructed, source, rtol=1e-10, atol=1e-10)

    def test_multilevel_reconstruction(self):
        rng = np.random.default_rng(7)
        source = rng.integers(0, 256, size=(64, 48)).astype(float)
        approximation, details = dwt2(source, levels=3)
        reconstructed = idwt2(approximation, details)
        np.testing.assert_allclose(reconstructed, source, rtol=1e-10, atol=1e-10)


if __name__ == "__main__":
    unittest.main()
