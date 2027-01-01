# SPDX-License-Identifier: AGPL-3.0-or-later
"""Independent native packet layout and relative pose checks for the fixture."""
import math
import struct
import unittest
from live_hzl_auth import teleport_ack, FixtureError, INITIAL_POSE
from live_stack_boot import vint

class TeleportTest(unittest.TestCase):
    def payload(self, identifier=1, pos=(1.,2.,3.), velocity=(0.,0.,0.), rot=(30.,45.), flags=0):
        return vint(identifier)+struct.pack(">6d2fI",*pos,*velocity,*rot,flags)
    def test_absolute(self):
        ack,pose=teleport_ack(self.payload(),None)
        self.assertEqual(ack,b"\x01"+struct.pack(">3d2f",1.,2.,3.,30.,45.))
        self.assertEqual(len(ack),33)
        self.assertEqual(pose,(1.,2.,3.,30.,45.))
    def test_multibyte_identifier_and_velocity(self):
        ack,pose=teleport_ack(self.payload(0x12345,velocity=(4.,5.,6.)),None)
        self.assertEqual(ack,vint(0x12345)+struct.pack(">3d2f",*pose))
        self.assertEqual(len(ack),len(vint(0x12345))+32)
    def test_relative(self):
        ack,pose=teleport_ack(self.payload(flags=0x19),(10.,20.,30.,40.,70.))
        self.assertEqual(pose,(11.,2.,3.,70.,90.))
        self.assertEqual(ack,b"\x01"+struct.pack(">3d2f",*pose))
    def test_motion_flags_not_pose_flags(self):
        _,pose=teleport_ack(self.payload(flags=0x1e0),None)
        self.assertEqual(pose,(1.,2.,3.,30.,45.))
    def test_initial_relative_pose(self):
        ack,pose=teleport_ack(self.payload(flags=0x1f),INITIAL_POSE)
        self.assertEqual(pose,(1.,2.,3.,30.,45.))
        self.assertEqual(ack,b"\x01"+struct.pack(">3d2f",*pose))
    def test_relative_without_previous(self):
        with self.assertRaises(FixtureError): teleport_ack(self.payload(flags=1),None)
    def test_truncated_and_trailing(self):
        for payload in (self.payload()[:-1],self.payload()+b"x"):
            with self.subTest(payload=len(payload)),self.assertRaises(FixtureError):
                teleport_ack(payload,None)
    def test_invalid_flag(self):
        with self.assertRaises(FixtureError): teleport_ack(self.payload(flags=0x200),None)
    def test_nonfinite(self):
        for v in (math.inf,-math.inf,math.nan):
            with self.subTest(value=v),self.assertRaises(FixtureError):
                teleport_ack(self.payload(pos=(v,0.,0.)),None)
    def test_nonfinite_relative(self):
        with self.assertRaises(FixtureError):
            teleport_ack(self.payload(pos=(1.7e308,0.,0.),flags=1),(1.7e308,0.,0.,0.,0.))
if __name__=="__main__": unittest.main(verbosity=2)
