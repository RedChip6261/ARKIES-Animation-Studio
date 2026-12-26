#!/usr/bin/env python3
"""Offline regression for source coverage, selection, and refusal boundaries."""
import copy
import json
import pathlib
import unittest
import selector as d

class DirectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib=d.load_json(d.ROOT,d.CAT)
        cls.recipe=d.load_json(d.ROOT,d.EP2)
        cls.project=d.load_json(d.ROOT,cls.recipe["source"])
        cls.plan=d.make_episode_plan(cls.lib,cls.recipe,cls.project)
    def selected(self,n):
        return {e["id"] for e in self.plan["shots"][n-1]["direction"]["skills"]}
    def test_actual_source_and_full_clock(self):
        self.assertEqual(d.validate_catalog(self.lib,d.ROOT),20)
        self.assertEqual((self.plan["cuts"],self.plan["frames"],self.plan["voice_cues"]),(35,3600,17))
        self.assertGreaterEqual(len({tuple(sorted(self.selected(s))) for s in range(1,36)}),12)
        self.assertEqual(self.plan["approval"]["full_render"],"blocked")
    def test_scene_specific_effects(self):
        self.assertEqual([i for i in range(1,36) if "volumetric_light" in self.selected(i)],[24])
        self.assertEqual([i for i in range(1,36) if "localized_bloom" in self.selected(i)],[35])
        self.assertTrue("milk_interaction" in self.selected(5) and "milk_interaction" not in self.selected(2))
        self.assertTrue("portrait_evidence" in self.selected(13) and "portrait_evidence" not in self.selected(1))
        self.assertTrue(all(not ({"water_shader","particle_systems"}&self.selected(i)) for i in range(1,36)))
    def test_reusable_profile(self):
        p=d.choose(self.lib,"water_generic","establish")
        water=next(s for s in p["skills"] if s["id"]=="water_shader")
        self.assertEqual(water["status"],"not_needed_e002")
    def test_forbid_water_in_conversation(self):
        with self.assertRaisesRegex(ValueError,"Forbidden"):
            d.choose(self.lib,"courtyard_day","dialogue",["water_shader"],episode="E002",shot=2)
    def test_forbid_bloom_in_conversation(self):
        with self.assertRaisesRegex(ValueError,"lacks a scene/shot reason"):
            d.choose(self.lib,"courtyard_day","dialogue",["localized_bloom"],episode="E002",shot=2)
    def test_forbid_steam_in_wrong_cut(self):
        with self.assertRaisesRegex(ValueError,"lacks a scene/shot reason"):
            d.choose(self.lib,"kitchen_dusk","hearth",["volumetric_light"],episode="E002",shot=25)
    def test_unknown_skill(self):
        with self.assertRaisesRegex(ValueError,"Unknown requested skill"):
            d.choose(self.lib,"action_generic","action",["unverified_skill"])
    def test_stale_timeline(self):
        p=copy.deepcopy(self.project);p["edits"]["E002"]["cuts"][3]["start"]+=1
        with self.assertRaisesRegex(ValueError,"Stale or missing recipe"):
            d.make_episode_plan(self.lib,self.recipe,p)
    def test_missing_shot(self):
        r=copy.deepcopy(self.recipe);r["shots"].pop()
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            d.make_episode_plan(self.lib,r,self.project)
    def test_final_not_authorized(self):
        r=copy.deepcopy(self.recipe);r["approval"]["full_render"]="approved"
        with self.assertRaisesRegex(ValueError,"does not authorize"):
            d.make_episode_plan(self.lib,r,self.project)

if __name__=="__main__":
    unittest.main()
