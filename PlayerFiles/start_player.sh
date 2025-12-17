#!/bin/bash
export PYTHONPATH=$PYTHONPATH:.
pip install -r requirements.txt
python3 player_client/client_main.py
