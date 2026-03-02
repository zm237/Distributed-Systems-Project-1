import pandas as pd
import matplotlib.pyplot as plt
import json

df = pd.read_json('results/results.json', lines=True)

# print(df)

handshake_times_df = df[df['event'] == 'server_connection_established'][['protocol', 'time-taken']].groupby('protocol').mean().reset_index()

# Create bar graph
plt.figure(figsize=(8, 6))
plt.bar(handshake_times_df['protocol'], handshake_times_df['time-taken'])
plt.xlabel('Protocol')
plt.ylabel('Time Taken (seconds)')
plt.title('Average Initial contact by Protocol')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('results/handshake_comparison.png')
# plt.show()


latency_df = df[df['event'] == 'latency_measured'][['protocol', 'payload-size', 'time-taken']].groupby(['protocol', 'payload-size']).mean().reset_index()

# print(latency_df)

# Create line graph for payload size vs time taken by protocol
plt.figure(figsize=(10, 6))

for protocol in latency_df['protocol'].unique():
    protocol_data = latency_df[latency_df['protocol'] == protocol]
    plt.plot(protocol_data['payload-size'], protocol_data['time-taken'], 
             marker='o', label=protocol.upper(), linewidth=2)

plt.xlabel('Payload Size (bytes)')
plt.ylabel('Time Taken (seconds)')
plt.title('Payload Size vs Time Taken by Protocol')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('results/payload_size_comparison.png')
# plt.show()

throughput_df = df[df['event'] == 'job_completed'][['protocol', 'time-taken', 'payload-size', 'num_of_clients', 'num_of_requests']] \
                .assign(throughput=lambda x: ((x['payload-size'] * x['num_of_clients'] * x['num_of_requests']) / x['time-taken']) / 1e6) \
                [['protocol', 'num_of_clients', 'throughput']].groupby(['protocol', 'num_of_clients']).mean().reset_index()


print(throughput_df)

# Create line graph for num_of_clients vs throughput by protocol
plt.figure(figsize=(10, 6))

for protocol in throughput_df['protocol'].unique():
    protocol_data = throughput_df[throughput_df['protocol'] == protocol]
    plt.plot(protocol_data['num_of_clients'], protocol_data['throughput'], 
             marker='o', label=protocol.upper(), linewidth=2)

plt.xlabel('Number of Clients')
plt.ylabel('Throughput (Mb/second)')
plt.title('Number of Clients vs Throughput by Protocol')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('results/throughput_comparison.png')
plt.show()