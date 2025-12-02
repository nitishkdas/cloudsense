import React from 'react';
import Sidebar from './Sidebar';
import StatCard from './StatCard';
import ChartCard from './ChartCard';
import TableCard from './TableCard';
import { Thermometer, Droplets, Signal, AlertCircle, Clock } from 'lucide-react';

const Dashboard = ({
  devices,
  selectedDevice,
  onDeviceSelect,
  sensorData,
  historicalData,
  isConnected,
  now
}) => {
  const currentData = selectedDevice ? sensorData[selectedDevice] : null;
  const isOnline = currentData && (now - currentData.lastSeen) < 10000;

  return (
    <div className="flex h-screen bg-muted/20">
      <Sidebar
        devices={devices}
        selectedDevice={selectedDevice}
        onDeviceSelect={onDeviceSelect}
        sensorData={sensorData}
        now={now}
      />

      <div className="flex-1 flex flex-col h-full overflow-hidden">
        {/* Header */}
        <header className="bg-card border-b border-border px-8 py-4 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-foreground">CloudSense Dashboard</h2>
            <p className="text-sm text-muted-foreground">
              {selectedDevice ? `Monitoring ${selectedDevice}` : 'Real-time IoT Sensor Monitoring'}
            </p>
          </div>
          
          <div className="flex items-center gap-4">
            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-medium border ${
              isConnected 
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200' 
                : 'bg-rose-50 text-rose-700 border-rose-200'
            }`}>
              <div className={`h-2 w-2 rounded-full ${isConnected ? 'bg-emerald-500' : 'bg-rose-500'}`} />
              {isConnected ? 'System Connected' : 'Disconnected'}
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="flex-1 overflow-y-auto p-8">
          {selectedDevice ? (
            <div className="space-y-8 max-w-7xl mx-auto">
              
              {/* Status Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <StatCard
                  title="Temperature"
                  value={currentData?.temperature?.toFixed(1) || '--'}
                  unit="°C"
                  icon={Thermometer}
                  color="bg-orange-500 text-orange-500"
                />
                <StatCard
                  title="Humidity"
                  value={currentData?.humidity?.toFixed(1) || '--'}
                  unit="%"
                  icon={Droplets}
                  color="bg-blue-500 text-blue-500"
                />
                <div className="bg-card rounded-xl border border-border shadow-sm p-6 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">Device Status</p>
                    <h3 className="text-2xl font-bold mt-1 flex items-center gap-2">
                      {isOnline ? 'Online' : 'Offline'}
                    </h3>
                  </div>
                  <div className={`p-3 rounded-full ${isOnline ? 'bg-emerald-100' : 'bg-slate-100'}`}>
                    <Signal className={`h-6 w-6 ${isOnline ? 'text-emerald-600' : 'text-slate-400'}`} />
                  </div>
                </div>
                <div className="bg-card rounded-xl border border-border shadow-sm p-6 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">Last Update</p>
                    <h3 className="text-lg font-bold mt-1">
                      {currentData?.timestamp 
                        ? new Date(currentData.timestamp * 1000).toLocaleTimeString()
                        : '--:--:--'}
                    </h3>
                  </div>
                  <div className="p-3 rounded-full bg-indigo-100">
                    <Clock className="h-6 w-6 text-indigo-600" />
                  </div>
                </div>
              </div>

              {/* Charts Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <ChartCard
                  title="Temperature History"
                  data={historicalData}
                  dataKey="temperature"
                  color="#f97316" // Orange-500
                  unit="°C"
                />
                <ChartCard
                  title="Humidity History"
                  data={historicalData}
                  dataKey="humidity"
                  color="#3b82f6" // Blue-500
                  unit="%"
                />
              </div>

              {/* Data Table */}
              <div className="h-[400px]">
                <TableCard
                  title="Recent Readings"
                  data={historicalData}
                />
              </div>

            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
              <div className="p-6 bg-muted rounded-full mb-4">
                <AlertCircle className="h-12 w-12 opacity-50" />
              </div>
              <h3 className="text-lg font-semibold mb-1">No Device Selected</h3>
              <p>Select a device from the sidebar to view live data.</p>
            </div>
          )}
        </main>
      </div>
    </div>
  );
};

export default Dashboard;
