import random
import unittest

from truth_planes import MAX_WIDTH, changes, evaluate, output


def scalar(x, gates):
    for j, one, zero in gates:
        if x & one == one and not x & zero:
            x ^= 1 << j
    return x


class PlaneTests(unittest.TestCase):
    def test_identity(self):
        for w in range(1, 11):
            p = evaluate(w, [])
            self.assertEqual([output(p, x) for x in range(1 << w)], list(range(1 << w)))
            self.assertEqual(changes(p), tuple(tuple((1 << w) if i == j else 0
                             for j in range(w)) for i in range(w)))

    def test_toggle(self):
        p = evaluate(1, [(0, 0, 0)])
        self.assertEqual(p, (1,))
        self.assertEqual(changes(p), ((2,),))

    def test_mixed_controls(self):
        p = evaluate(3, [(2, 1, 2)])
        self.assertEqual([output(p, x) for x in range(8)], [0, 5, 2, 3, 4, 1, 6, 7])
        self.assertEqual(changes(p), ((8, 0, 4), (0, 8, 4), (0, 0, 8)))

    def test_bad_gate(self):
        for gate in [(0,1,0), (2,0,4), (1,4,4), (3,1,0), (-1,0,1), (0,8,0),
                     (0,0,-1), (True,0,0), (0,0.5,0)]:
            with self.assertRaises(ValueError):
                evaluate(3, [gate])

    def test_bounds(self):
        for w in [True, 0, -1, MAX_WIDTH+1, 1.0]:
            with self.assertRaises(ValueError):
                evaluate(w, [])
        for p in [(), (4,), (-1,), (2, 16), (None,)]:
            with self.assertRaises(ValueError):
                changes(p)
        for x in [True, -1, 4]:
            with self.assertRaises(ValueError):
                output((1,1), x)

    def test_all_two_wire_networks_up_to_length_three(self):
        from itertools import product
        gates = [(0,0,0), (0,2,0), (0,0,2), (1,0,0), (1,1,0), (1,0,1)]
        for length in range(4):
            for network in product(gates, repeat=length):
                self.compare(2, network)

    def test_random(self):
        rng = random.Random(1701)
        for w in range(1, 11):
            for _ in range(25):
                gates = []
                for _ in range(rng.randrange(1, 60)):
                    t = rng.randrange(w)
                    enabled = rng.randrange(1 << w) & ~(1 << t)
                    pos = rng.randrange(1 << w) & enabled
                    gates.append((t, pos, enabled ^ pos))
                self.compare(w, gates)

    def compare(self, w, gates):
        p = evaluate(w, iter(gates))
        vals = [scalar(x, gates) for x in range(1 << w)]
        self.assertEqual([output(p,x) for x in range(1 << w)], vals)
        self.assertEqual(sorted(vals), list(range(1 << w)))
        self.assertEqual(evaluate(w, [*gates, *reversed(gates)]), evaluate(w, []))
        expected = tuple(tuple(sum(((v ^ vals[x ^ (1 << a)]) >> b) & 1
                         for x, v in enumerate(vals))
                         for b in range(w)) for a in range(w))
        self.assertEqual(changes(p), expected)


if __name__ == "__main__":
    unittest.main()
