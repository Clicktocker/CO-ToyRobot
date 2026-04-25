# Eoin Brennan | Python Robot Coding example
# Table top robot operating within a 5 x 5 unti space and performing single unit move operations based on a coordinate direction

# IMPORTS
import sys                          # Used to handle sys arguments passing in
import logging                      # Log file integration
import os                           # Checking file paths 
import numpy as np                  # For robotics translation mathematics
from types import SimpleNamespace   # For simplified customisable range variables

from robot import Robot             # Custom library representing a simulated robot

# ******************************************
# Program definition variables


logger= logging.getLogger(__name__)     # Setting logger
range = SimpleNamespace(x = 5, y = 5)   # Customisable area for robot sim
    
# ******************************************
# Static program characteristics

# Representing each direction by matching its term to corresponding translation
# Using this method allows inc/dec pointer to represent right/left rotations
# Furthermore, new rotations can be added into this array such as 45 degree rotations
class Direction:
    def __init__(self, name, translation):
        self.name = name
        self.translation = translation

directions = [
    Direction( "NORTH",  np.array([ 0, 1])),
    Direction( "EAST",   np.array([ 1, 0])),
    Direction( "SOUTH",  np.array([ 0,-1])),
    Direction( "WEST",   np.array([-1, 0]))
]

# Validates place command inputs before processing
# Takes place command, returns True/False for pass and x, y, and direction parameters
def Validate_Place(input):
    global directions   # Uses directions for reference
    logger.info('Validating Place command inputs: ' + input.strip())
    # Break command into correct structure
    input = input[5:] # Removes the 'place' from the start of the message to get the parameters alone
    params = input.split(",")

    if len(params) != 3:
        # Expecting three parameters, error if not
        logger.warning('Returning fail, unexpected number of parameters for place command.')
        return False, x, y, ""
    
    for i, param in enumerate(params):       
        params[i] = param.strip()    # Remove leading/trailing white space from each parameter

    if params[0].isdigit() and params[1].isdigit():
        # Checking that the first two parameters are valid numbers
        for dir in directions:
            # Iterate and check against list of accepted directions
            if params[2] == dir.name:
                # Convert to output param type and return values
                x = int(params[0])
                y = int(params[1])

                logger.info('Place parameters passed validation')
                return True, x, y, dir.name
            
    # Input failed tests, report fail and 'null' values
    logger.warning('Place parameters failed validation')
    return False, 0, 0, ""

# Validates that the provided position is within the robot area
# Takes coord np.array, returns True/False
def Validate_Position(pos):
    # Check that position is within grid range
    logger.info('Validating position within range')
    if pos[0] < 0 or pos[0] > range.x:
        #Position is out of x range
        logger.warning('Position out of range')
        return False
    if pos[1] < 0 or pos[1] > range.y:
        #Position is out of y range
        logger.warning('Position out of range')
        return False
    
    # X and Y are valid, return true
    logger.info('Position validated within range')
    return True

# Vaidates commands without parameters, checks for unexpected characters
# Returns true/false for valid
def Validate_Simple_Command(input, command):
    if input.strip() == command:
        logger.info("Command validated for processing")
        return True
    logger.warning("Command failed validation")
    return False

# Processes input file, reading each command and calling its corresponding handler
# Takes input file, does not return value
def Process_File(inputFile):
    
    for lineNum, line in enumerate(inputFile):
        logger.info(f'Reading line {lineNum+1} of input file')
        line = line.upper() # Upper case the input for standard processing

        # Iterate through cases for match, then call corresponding handler
        readSuccess = False
        for instruction, func in cases.items(): 
            if line.startswith(instruction):
                readSuccess = True
                logger.info(f'Calling handler for command: [{instruction}]')
                func(line)
        if not(readSuccess): logger.warning("Line not an expected command type")

# Handles the place command
def Handle_Place(line):
    global robotStartFlag
    global robot
    # Check flag before processing
    if not(robotStartFlag):

        valid, x, y, facing = Validate_Place(line)
        if valid:
            position = np.array([x,y])
        
            # Validate the provided position is within specified range
            if Validate_Position([x,y]):
                robot = Robot(position, facing, directions)
                robotStartFlag = True
                logger.info("Place command complete")
            else:
                logger.warning("Skipped command. Positions out of range")
        else:
            logger.warning("Skipped command. Place params invalid")
    else:
        logger.warning("Skipped command. Robot already placed")

def Handle_Move(line):
    global robotStartFlag
    global robot
    if robotStartFlag:
        # Validate command
        if Validate_Simple_Command(line, 'MOVE'):
            # Validated
            logger.info("Fetching current state of robot")
            position, facing = robot.Report_Position()
            # Validate that move request would be in safe range
            if Validate_Position (position + facing.translation):
                logger.info("Commanding robot to move")
                robot.Move_Forward()
            else:
                logger.warning('Robot would move out of bounds, not passed to robot sim')
    else:
        logger.warning("Command skipped, robot not placed yet")

def Handle_Left(line):
    global robotStartFlag
    global robot
    if robotStartFlag:
        if Validate_Simple_Command(line, 'LEFT'):
            # Validated
            logger.info("Command robot to turn left")
            robot.Turn_Left()
    else:
        logger.warning("Command skipped, robot not placed yet")

def Handle_Right(line):
    global robotStartFlag
    global robot
    if robotStartFlag:
        if Validate_Simple_Command(line, 'RIGHT'):
            # Validated
            logger.info("Command robot to turn right")
            robot.Turn_Right()
    else:
        logger.warning("Command skipped, robot not placed yet")

def Handle_Report(line):
    global robotStartFlag
    global robot
    if robotStartFlag:
        if Validate_Simple_Command(line, "REPORT"):
            # Validated
            logger.info("Getting position data from robot")
            position, facing = robot.Report_Position()
            # Receive response and display it to the user
            logger.info("Reporting position data to user")
            print("Reporting robot position...")
            print(f'Position: {position}')
            print(f'Orientation: {facing.name}')
    else:
        logger.warning("Command skipped, robot not placed yet")

# Mapping cases to handler functions for easy reference
cases = {
    "PLACE" : Handle_Place,
    "MOVE"  : Handle_Move,
    "LEFT"  : Handle_Left,
    "RIGHT" : Handle_Right,
    "REPORT": Handle_Report    
}

# Initial flag used to ignore commands before first placement of robot
robotStartFlag = False

# ******************************************
# PROGRAM START

def main():

    logFormat = '%(asctime)s [CONTROLLER] [%(levelname)s] %(message)s'
    logging.basicConfig(format=logFormat, filename='robotSim.log', level=logging.INFO)

    logger.info('Started Apllication')

    # Check if program started with input file argument
    if len(sys.argv) > 1:
        # Argument passes, check if file is valid
        fileName = sys.argv[1]
        filePath = "./" + fileName
        if os.path.exists(filePath):
            print("Processing input file...")
            inputFile = open(filePath, "r")
            Process_File(inputFile)
        else:
            print("File not found, exiting program.")
            logger.warning('No input file provided')
    else:
        print("Incorrect parameters passed")
        logger.warning('Incorrect Parameters Passed on startup')
    # Validate file exists and is readable, call processFile

    logger.info('Application finished\n')
    input("Press Enter to exit")  # Keep the shell open


if __name__ == '__main__':
    if True:
        main()
    else:
        try:
            main()
        except Exception as e:
            print(f"An error occurred: {e}")
            logger.error(f'Error occurred in program operation: {e}')
            input("Press Enter to exit")
            sys.exit(1)