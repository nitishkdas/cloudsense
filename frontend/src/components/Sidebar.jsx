import React from 'react';
import { Wifi, WifiOff, Cpu, Activity } from 'lucide-react';
import { cn } from '../lib/utils';

const Sidebar = ({ devices, selectedDevice, onDeviceSelect, sensorData, now }) => {
  return (
    <div className="flex flex-col h-full w-64 bg-card border-r border-border">
      <div className="p-6 flex items-center gap-2 border-b border-border">
        <div className="h-8 w-8 rounded-lg bg-primary flex items-center justify-center text-primary-foreground">
          <Activity className="h-5 w-5" />
        </div>
        <span className="font-bold text-lg tracking-tight">IoT Monitor</span>
      </div>

      <div className="flex-1 overflow-y-auto py-4">
        <div className="px-4 mb-2 text-xs font-semibold text-muted-foreground uppercase tracking-wider">
          Devices
        </div>
        
        {devices.length === 0 ? (
          <div className="px-6 py-4 text-sm text-muted-foreground flex flex-col items-center text-center">
            <Cpu className="h-8 w-8 mb-2 opacity-20" />
            <span>No devices detected</span>
          </div>
        ) : (
          <div className="space-y-1 px-2">
            {devices.map(deviceId => {
              const data = sensorData[deviceId];
              const isOnline = data && (now - data.lastSeen) < 10000;
              
              return (
                <button
                  key={deviceId}
                  onClick={() => onDeviceSelect(deviceId)}
                  className={cn(
                    "w-full flex items-center justify-between px-3 py-2.5 rounded-md text-sm transition-all",
                    selectedDevice === deviceId 
                      ? "bg-primary text-primary-foreground shadow-sm" 
                      : "text-muted-foreground hover:bg-muted hover:text-foreground"
                  )}
                >
                  <div className="flex items-center gap-3">
                    <Cpu className="h-4 w-4" />
                    <span className="font-medium">{deviceId}</span>
                  </div>
                  
                  <div className={cn(
                    "h-2 w-2 rounded-full ring-2 ring-background",
                    isOnline ? "bg-emerald-500" : "bg-slate-300"
                  )} />
                </button>
              );
            })}
          </div>
        )}
      </div>

      <div className="p-4 border-t border-border">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <div className="h-2 w-2 rounded-full bg-emerald-500" />
          <span>Online</span>
          <div className="h-2 w-2 rounded-full bg-slate-300 ml-2" />
          <span>Offline</span>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;

