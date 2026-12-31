#!/bin/sh
# Every picture of the factory stretch, laptop and phone. Carries on where it stopped. About two hours.
cd "$(dirname "$0")"; F="sh film.sh"
$F depth_roof 1600 900 1 wide depth 1-23,36-54; $F depth_roof 1920 1080 1 wide depth 24-35; $F depth_rooftall 720 1280 1 tall depth 1-21,31-45; $F depth_rooftall 900 1600 1 tall depth 22-30
$F flight_roof 1920 1080 24 wide film 24-35; $F flight_roof 1600 900 16 wide film 1-23,36-54; $F flight_rooftall 900 1600 24 tall film 22-30; $F flight_rooftall 720 1280 16 tall film 1-21,31-45
echo ALL DONE
