import pandas as pd
import matplotlib.pyplot as plt
import json

df = pd.read_json('results/results.json', lines=True)

# print(df)

# Graph for initial contact time by protocol
handshake_times_df = df[df['event'] == 'server_connection_established'][['protocol', 'time-taken']]
handshake_times_df['time-taken'] = handshake_times_df['time-taken'] * 1000  # Convert to milliseconds
handshake_times_df = handshake_times_df.groupby('protocol').mean().reset_index()


plt.figure(figsize=(8, 6))
plt.bar(handshake_times_df['protocol'], handshake_times_df['time-taken'])
plt.xlabel('Protocol')
plt.ylabel('Time Taken (milliseconds)')
plt.title('Average Initial contact by Protocol')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('results/handshake_comparison.png')
# plt.show()

# Graph for payload size vs time taken by protocol
latency_df = df[df['event'] == 'latency_measured'][['protocol', 'payload-size', 'time-taken']]
latency_df['time-taken'] = latency_df['time-taken'] * 1000  # Convert to milliseconds
latency_df = latency_df.groupby(['protocol', 'payload-size']).mean().reset_index()

# Create line graph for payload size vs time taken by protocol
plt.figure(figsize=(10, 6))

for protocol in latency_df['protocol'].unique():
    protocol_data = latency_df[latency_df['protocol'] == protocol]
    plt.plot(protocol_data['payload-size'], protocol_data['time-taken'], 
             marker='o', label=protocol.upper(), linewidth=2)

plt.xlabel('Payload Size (bytes)')
plt.ylabel('Time Taken (milliseconds)')
plt.title('Payload Size vs Server Work Item Completion Time by Protocol')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('results/payload_size_comparison.png')
# plt.show()

# Graph for num_of_clients vs latency taken by protocol
latency_df_client = df[df['event'] == 'latency_measured'][['protocol', 'num_of_clients', 'time-taken']]
latency_df_client['time-taken'] = latency_df_client['time-taken'] * 1000  # Convert to milliseconds
latency_df_client = latency_df_client.groupby(['protocol', 'num_of_clients']).mean().reset_index()

# Create line graph for num_of_clients vs time taken by protocol
plt.figure(figsize=(10, 6))
for protocol in latency_df_client['protocol'].unique():
    protocol_data = latency_df_client[latency_df_client['protocol'] == protocol]
    plt.plot(protocol_data['num_of_clients'], protocol_data['time-taken'], 
             marker='o', label=protocol.upper(), linewidth=2)
    
plt.xlabel('Number of Clients')
plt.ylabel('Time Taken (milliseconds)')
plt.title('Number of Clients vs Server Work Item Completion Time by Protocol')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('results/num_of_clients_comparison.png')
# plt.show()

# Graph for num_of_clients vs throughput by protocol
throughput_df = df[df['event'] == 'job_completed'][['protocol', 'time-taken', 'payload-size', 'num_of_clients', 'num_of_requests']] \
                .assign(throughput=lambda x: ((x['payload-size'] * x['num_of_clients'] * x['num_of_requests']) / x['time-taken']) / 1e6) \
                [['protocol', 'num_of_clients', 'throughput']].groupby(['protocol', 'num_of_clients']).mean().reset_index()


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

# Graph for payload size vs throughput by protocol
throughput_df_payload = df[df['event'] == 'job_completed'][['protocol', 'time-taken', 'payload-size', 'num_of_clients', 'num_of_requests']] \
                .assign(throughput=lambda x: ((x['payload-size'] * x['num_of_clients'] * x['num_of_requests']) / x['time-taken']) / 1e6) \
                [['protocol', 'payload-size', 'throughput']].groupby(['protocol', 'payload-size']).mean().reset_index()


# Create line graph for payload size vs throughput by protocol
plt.figure(figsize=(10, 6))
for protocol in throughput_df_payload['protocol'].unique():
    protocol_data = throughput_df_payload[throughput_df_payload['protocol'] == protocol]
    plt.plot(protocol_data['payload-size'], protocol_data['throughput'], 
             marker='o', label=protocol.upper(), linewidth=2)
    
plt.xlabel('Payload Size (bytes)')
plt.ylabel('Throughput (Mb/second)')
plt.title('Payload Size vs Throughput by Protocol')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('results/throughput_payload_comparison.png')
plt.show()

