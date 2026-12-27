#!/usr/bin/python

import sys
import json
import os
import argparse
from typing import NamedTuple
from pathlib import Path

import ConfigDb 
import VideoDisp

import cv2
import numpy as np

threshold = 0

config = ConfigDb.get_instance()
config.create_value("verbose", False)


def verbose_callback(key, value):
    if key == "verbose":
        print(f"Verbose mode changed to: {value}")  

class Frames(NamedTuple):
    frame: np.ndarray
    grey: np.ndarray
    diffrence: np.ndarray
    threshold: np.ndarray

def extract_motion_fd(video_path, outfile):
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    if ret:
        cap.release()
        return

    current = Frames(
        frame=frame,
        grey=cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY),
        diffrence=None,
        threshold=None,
    )

    if videofile:
        videofile.write(current.frame)

        while ret:
            ret, current_frame = cap.read()
            if not ret:
                break

                current = Frames(
                frame=current_frame,
                grey=cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY),
                diffrence=None,
                threshold=None,
            )

            current = current._replace(
                diffrence=cv2.absdiff(previous.grey, current.grey),
                threshold=cv2.threshold(
                    cv2.absdiff(previous.grey, current.grey), 30, 255, cv2.THRESH_BINARY
                )[1],
            )

            if videofile:
                videofile.write(current.frame)

            cv2.imshow("Grayscale", current.threshold)

            if cv2.waitKey(40) == 27:
             break

        previous = current

    cv2.destroyAllWindows()
    cap.release()


def main(input_path, outfile, options):
    print(input_path, outfile)
    vid=VideoDisp()
    vid.Start()

    if input_path == 0:
        extract_motion_fd(0, outfile)
    else:
        extract_motion_fd(input_path, outfile)


if __name__ == "__main__":
    current_dir = os.getcwd()
    print(current_dir)

    parser = argparse.ArgumentParser(
        prog="MotionExtraction",
        description="Identifies motion occurring in the video",
    )
    parser.add_argument(
        "--config",
        help="Path to a JSON configuration file",
    )
    parser.add_argument(
        "--input",
        nargs="?",
        help="Camera id number or input file path to process",
    )
    parser.add_argument("--config", help="Path to a JSON configuration file")
    parser.add_argument(
        "--input",
        nargs="?",
        help="Camera id number or input file path to process",
    )
    parser.add_argument(
        "--output",
        nargs="?",
        help="File path in which to save video output",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()
    saveConfig = False

    config.register_callback("verbose", verbose_callback)

    # Set defaults.
    config.create_value("input", 0)
    config.create_value("verbose", False)
    video_output_path = current_dir + "/motion_extraction/output.avi"
    config.create_value("output", video_output_path)
    config.create_value("configPath", None)
    config.create_value("saveConfig", False)
    configPath = str(Path.home() / "irconfig.json")

    if args.config is not None:
        configPath = args.config
        config.load_from_json(configPath)
        config.create_value("configPath", configPath)
        config.create_value("saveConfig", True)
        saveConfig = True

    options = {
        "input": 0,
        "output": video_output_path,
        "verbose": False,
    }

    if args.input is not None:
        input_value = args.input
        if input_value.isdigit():
            input_value = int(input_value)
        options["input"] = input_value
        config.update_value("input", input_value)
        saveConfig = True

    if args.output is not None:
        options["output"] = args.output
        config.update_value("output", args.output)
        saveConfig = True

    if args.verbose:
        options["verbose"] = True
        config.update_value("verbose", True)
        saveConfig = True

    main(options["input"], options["output"], options)
    