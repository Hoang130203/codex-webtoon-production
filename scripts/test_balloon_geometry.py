import math
import unittest
try:
    import balloon_geometry as engine
except ImportError:
    engine=None

class SpeakerGeometryTests(unittest.TestCase):
    def need_engine(self):
        self.assertIsNotNone(engine,'Speaker-aware geometry is absent; fixed left/right tails cannot identify the speaker.')
    def test_tail_points_into_speaker_face_from_side(self):
        self.need_engine()
        g=engine.plan_balloon([15,1910,420,190],[265,2270],face=[130,2110,240,240])
        tip=g['tip'];v=g['terminal_direction'];target=[265-tip[0],2270-tip[1]]
        cosine=sum(a*b for a,b in zip(v,target))/(math.hypot(*v)*math.hypot(*target))
        self.assertGreater(cosine,.999)
        self.assertLess(tip[1],2270)
        self.assertFalse(engine.inside(tip,[130,2110,240,240]))
    def test_all_quadrants_have_correct_ownership(self):
        self.need_engine()
        for mouth,face in [([40,400],[10,330,90,140]),([500,400],[450,330,100,140]),([40,40],[10,10,90,140]),([500,40],[450,10,100,140])]:
            g=engine.plan_balloon([180,180,200,130],mouth,face=face)
            tip=g['tip'];v=g['terminal_direction'];to=[mouth[0]-tip[0],mouth[1]-tip[1]]
            self.assertGreater(sum(a*b for a,b in zip(v,to)),0)
            self.assertGreaterEqual(engine.distance(tip,mouth),12)
    def test_tail_and_body_are_one_closed_outline(self):
        self.need_engine()
        g=engine.plan_balloon([100,100,300,170],[600,500],face=[540,420,140,170])
        self.assertGreater(len(g['outline']),100)
        self.assertEqual(g['outline'][0],g['outline'][-1])
        self.assertLess(min(engine.distance(p,g['tip']) for p in g['outline']),.1)
    def test_no_tail_for_narration(self):
        self.need_engine()
        g=engine.plan_balloon([100,100,300,170],None)
        self.assertIsNone(g['tip'])
    def test_long_gutter_does_not_make_a_ribbon_tail(self):
        self.need_engine()
        g=engine.plan_balloon([15,1660,460,240],[265,2270],face=[130,2110,240,240])
        length=sum(engine.distance(a,b) for a,b in zip(g['tail'],g['tail'][1:]))
        self.assertLessEqual(length,110,'A correct direction must not create a long ribbon over the art')
    def test_route_avoids_speaker_hand(self):
        self.need_engine()
        g=engine.plan_balloon([25,60,450,270],[720,295],face=[615,140,190,245],via=[[600,115],[600,280]],obstacles=[[495,190,85,310]])
        self.assertFalse(g['collisions'],g['collisions'])
    def test_tail_edges_also_avoid_obstacle(self):
        self.need_engine()
        obs=[482,202,90,90]
        g=engine.plan_balloon([25,60,450,270],[720,220],face=[640,140,160,200],obstacles=[obs])
        self.assertFalse(g['collisions'])
        self.assertFalse(any(engine.inside(p,obs) for p in g['outline']))
    def test_completely_blocked_tail_raises(self):
        self.need_engine()
        # Wall overlapping the entire speaker-facing right side leaves zero unobstructed exit.
        wall=[240,0,400,600]
        with self.assertRaises(ValueError):
            engine.plan_balloon([25,60,440,270],[720,220],face=[640,140,160,200],obstacles=[wall])

if __name__=='__main__':unittest.main()
