# Supporter program for the robot class
# The robot is a simple class representing dumb control, in that it will perform whatever action is recieved
# Representing it as a seperate entitiy allows us to view it as an externally controlled device which main.py being the controller logic
import logging


class Robot:
    def __init__(self, position=(0,0), facing= 'NORTH', directions=[0]):
        self.position = position # Starting position of the robot
        self.dir = directions # List of directions the robot can face and their corresponding translations

        # Check facing to choose starting pointer value
        for i, dir in enumerate(directions):
            if dir.name == facing:
                self.dirPointer = i
                break


        # Setup robot logging
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.FileHandler('robotSim.log', mode='a', encoding='utf-8')
            formatter = logging.Formatter('%(asctime)s [ ROBOTSIM ] [%(levelname)s] %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

        self.logger.propagate = False
        self.logger.info(f'Robot Instantiated at position: {self.position}')

    def Move_Forward(self):
        # Update position by adding current direction translation
        self.position = self.position + self.dir[self.dirPointer].translation
        self.logger.info(f'Robot driving forward, new position: {self.position} facing {self.dir[self.dirPointer].name}')
        

    def Turn_Left(self):
        self.logger.info('Robot turning to left')
        if self.dirPointer == 0:
            # Wrap to end of list (length - 1 since indexing from 0)
            self.dirPointer = len(self.dir) - 1
        else:
            # Decrement the pointer, representing a left turn
            self.dirPointer -= 1
        self.logger.info(f'Robot now facing {self.dir[self.dirPointer].name}')
        

    def Turn_Right(self):
        self.logger.info('Robot turning to right')
        if self.dirPointer == len(self.dir) -1:
            # Wrap to first element in direction list
            self.dirPointer = 0
        else:
            # Increment pointer, representing a right turn
            self.dirPointer += 1
        self.logger.info(f'Robot now facing {self.dir[self.dirPointer].name}')
        

    def Report_Position(self):
        self.logger.info(f'Reporting position to controller: {self.position} facing {self.dir[self.dirPointer].name}')
        return(self.position, self.dir[self.dirPointer])