"""Spring: follow-through. The body moves first, loose parts arrive later."""


class Spring:
    def __init__(self, bone, source="bob", gain=200, stiffness=170, damping=9, axis="x", limit=38):
        self.bone, self.source, self.gain = bone, source, gain
        self.k, self.c, self.axis, self.limit = stiffness, damping, axis, limit

    def solve(self, drive, loop, fps):
        """drive: body height per frame. Returns the lag angle per frame, in degrees."""
        n, sub, dt = len(drive), 8, 1 / (fps * 8)
        at = (lambda i: drive[i % n]) if loop else (lambda i: drive[max(0, min(n - 1, i))])
        speed = [(at(i + 1) - at(i - 1)) * fps / 2 for i in range(n)]
        sp = (lambda i: speed[i % n]) if loop else (lambda i: speed[max(0, min(n - 1, i))])
        angle = rate = 0.0
        out = []
        for cycle in range(6 if loop else 1):               # repeat until the loop is seamless
            out = []
            for i in range(n):
                out.append(max(-self.limit, min(self.limit, angle)))
                acc = (sp(i + 1) - sp(i - 1)) * fps / 2
                for _ in range(sub):
                    rate += (-self.k * angle - self.c * rate - self.gain * acc) * dt
                    angle += rate * dt
        return out

    def add_to(self, poses, drive, loop, fps):
        for p, a in zip(poses, self.solve(drive, loop, fps)):
            p.rot(self.bone, **{self.axis: a})
