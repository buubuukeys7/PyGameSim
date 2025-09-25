from dataclasses import dataclass, field
from typing import Tuple
import pygame

@dataclass
class Ball:
    x: float
    y: float
    vy: float                  # vertical velocity (pixels/s)
    radius: int
    color: Tuple[int, int, int]
    restitution: float
    id: int = field(default=0)

    def update(self, dt: float, gravity: float, ground_y: float):
        # Apply gravity
        self.vy += gravity * dt
        self.y += self.vy * dt

        # Collision with ground
        if self.y + self.radius >= ground_y:
            self.y = ground_y - self.radius
            self.vy = -self.vy * self.restitution
            if abs(self.vy) < 20.0:
                self.vy = 0.0

        # Collision with ceiling
        if self.y - self.radius <= 0:
            self.y =  self.radius
            self.vy = -self.vy * self.restitution
            if abs(self.vy) < 20.0:
                self.vy = 0.0

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)