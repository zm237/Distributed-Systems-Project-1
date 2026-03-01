import pandas as pd
import matplotlib.pyplot as plt
import json

df = pd.read_json('results/results.json', lines=True)

# print(df)

time_to_finish_vs_payload_size = df[df['event'] == 'job_completed'][['protocol', 'payload-size', 'time-taken']]

print(time_to_finish_vs_payload_size)