print(gyr_data.head())
def GyroscopeGraph(gyr_data):
    #Graph of the gyroscope data
    import matplotlib.pyplot as plt

    #Convert time from milliseconds to minutes (this recording is 30 minutes long)
    gyr_time = gyr_data['Time (ms)'] / 1000 / 60

    fig, ax = plt.subplots(figsize=(10, 4))

    #Plot each axis, converted from raw values to degrees per second (16.4 raw = 1 deg/s)
    for axis, colour in zip(['gyrX', 'gyrY', 'gyrZ'], ['tab:blue', 'tab:orange', 'tab:green']):
        ax.plot(gyr_time, gyr_data[axis] / 16.4, '-', color=colour, linewidth=1, label=axis[-1])

    ax.axhline(0, color='grey', linestyle=':') #line at zero = not rotating
    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Rotation speed (°/s)')
    ax.legend(title='Axis', frameon=False)

    #Tidy the layout, save a copy for the report, and show the graph
    plt.tight_layout()
    plt.savefig('gyroscope_graph.png', dpi=300)
    plt.show()

