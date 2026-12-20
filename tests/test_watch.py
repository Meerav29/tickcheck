"""Synthetic tests. No recordings, network access or account required."""
import sys
import tempfile
import unittest
from pathlib import Path

import av
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"plugins"/"watch-check"/"skills"/"watch-check"/"scripts"))
from timing import offset, drift
from phase import measure
from evidence import sample, envelope


class Checks(unittest.TestCase):
    def test_rollover(self):
        self.assertEqual(offset("12:00:03","11:59:58")["signed_offset_s"], 5)
        self.assertEqual(offset("23:59:59","00:00:03",24)["signed_offset_s"], -4)
        with self.assertRaises(ValueError):
            offset("06:00:00","12:00:00")

    def test_offsets(self):
        self.assertEqual(offset("04:03:50","16:04:00")["signed_offset_s"], -10)
        self.assertEqual(offset("04:04:46","16:04:00")["signed_offset_s"], 46)
        self.assertEqual(offset("04:03:22","16:04:00")["signed_offset_s"], -38)

    def test_limits(self):
        self.assertIsNone(drift(150, .1, 1)["linear_projection_s_per_day"])
        self.assertIsNone(drift(120, -.0686)["linear_projection_s_per_day"])
        self.assertEqual(drift(3600, 1, 1)["direction"],"unresolved")
        for args in [(0,1,1), (100,1,-1), (10,float("nan"),1)]:
            with self.assertRaises(ValueError):
                drift(*args)

    def test_day(self):
        self.assertEqual(drift(86400,-4,1)["linear_projection_s_per_day"], -4)
        self.assertEqual(drift(43200,2,.2)["projected_change_error_s_per_day"], .4)

    def test_phase(self):
        t = np.arange(60000)/1000
        x = np.cos(2*np.pi*5*t*(1-.0004))
        d = measure(t,x,5,10)
        self.assertAlmostEqual(d[-1]["relative_delay_ms"],20,delta=.35)
        with self.assertRaises(ValueError):
            measure(t,x*0,5,10)
        with self.assertRaises(ValueError):
            measure(t,t,600,10)

    def test_frames_without_audio(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            path = out/"test.mp4"
            with av.open(str(path),"w") as a:
                v = a.add_stream("mpeg4",rate=24)
                v.width = v.height = 64
                for i in range(48):
                    b = np.zeros((64,64,3),dtype=np.uint8)
                    b[:32,:32] = (i//4%2)*255
                    for p in v.encode(av.VideoFrame.from_ndarray(b,format="rgb24")):
                        a.mux(p)
                for p in v.encode(None):
                    a.mux(p)
            result = sample(path,out,[(0,0,32,32)])
            self.assertEqual([f["index"] for f in result["frames"]],[0,24,47])
            self.assertIsNone(envelope(path,out,0))
            data = np.loadtxt(out/"motion.csv",delimiter=",",skiprows=1)
            self.assertEqual(int((data[:,1]>100).sum()),11)


if __name__ == "__main__":
    unittest.main()
