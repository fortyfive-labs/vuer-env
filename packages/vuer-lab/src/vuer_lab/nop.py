"""The nop agent: repeat the one action that keeps the robot where it is."""


class Policy:
    def __init__(self, action):
        self.action = action

    def __call__(self, observation):
        return self.action
