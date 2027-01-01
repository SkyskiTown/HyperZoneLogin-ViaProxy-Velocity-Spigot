#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
import math
import struct
import unittest
from live_hzl_auth import FixtureError
from live_stack_boot import vint
from live_viaproxy_legacy import old_pose, LEGACY

class LegacyPose(unittest.TestCase):
    def packet(self,flags=0,xyz=(1.,64.,2.),yaw=30.,pitch=15.):
        return struct.pack(">3d2fB",*xyz,yaw,pitch,flags)
    def test_18_absolute(self):
        self.assertEqual(old_pose(self.packet(),(0.,0.,0.,0.,0.),47),((1.,64.,2.,30.,15.),None))
    def test_19_teleport_varint(self):
        self.assertEqual(old_pose(self.packet()+vint(300),(0.,0.,0.,0.,0.),107),((1.,64.,2.,30.,15.),300))
    def test_relative(self):
        pose,_=old_pose(self.packet(0b10001),(10.,20.,30.,40.,50.),47)
        self.assertEqual(pose,(11.,64.,2.,30.,65.))
    def test_short(self):
        with self.assertRaises(FixtureError):old_pose(b"\0",(0.,0.,0.,0.,0.),47)
    def test_bad_flag(self):
        with self.assertRaises(FixtureError):old_pose(self.packet(0x20),(0.,0.,0.,0.,0.),47)
    def test_nan(self):
        with self.assertRaises(FixtureError):old_pose(self.packet(xyz=(math.nan,0.,0.)),(0.,0.,0.,0.,0.),47)
    def test_trailing(self):
        with self.assertRaises(FixtureError):old_pose(self.packet()+b"\0",(0.,0.,0.,0.,0.),47)
    def test_protocol_map(self):
        self.assertEqual((LEGACY[47]["move"],LEGACY[107]["accept"],LEGACY[107]["move"]),(6,0,13))
if __name__=="__main__":unittest.main()
