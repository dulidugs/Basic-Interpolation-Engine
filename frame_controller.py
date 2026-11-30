class FrameController:
    def __init__(self):
        self.physics_hz = 30      
        self.render_fps = 60      
        self.slow_factor = 1.0   
        self.accumulator = 0.0    
        self.max_frame_ms = 250   

    def step_ms(self):
        return 1000 / self.physics_hz

    def add_time(self, frame_ms):
        if frame_ms > self.max_frame_ms:
            frame_ms = self.max_frame_ms
        self.accumulator += frame_ms * self.slow_factor

    def need_step(self):
        return self.accumulator >= self.step_ms()

    def consume_step(self):
        self.accumulator -= self.step_ms()

    def alpha(self):
        return self.accumulator / self.step_ms()

    def set_physics_hz(self, new_hz):
        a = self.alpha()
        self.physics_hz = new_hz
        self.accumulator = a * self.step_ms()