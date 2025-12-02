import React from 'react';
import { Thermometer, Droplets, Clock } from 'lucide-react';
import { cn } from '../lib/utils';

const StatCard = ({ title, value, unit, icon: Icon, trend, color }) => {
  return (
    <div className="bg-card rounded-xl border border-border shadow-sm p-6">
      <div className="flex items-center justify-between mb-4">
        <div className={cn("p-2 rounded-lg bg-opacity-10", color)}>
          <Icon className={cn("h-5 w-5", color.replace('bg-', 'text-'))} />
        </div>
        {trend && (
          <span className={cn(
            "text-xs font-medium px-2 py-1 rounded-full",
            trend > 0 ? "bg-emerald-100 text-emerald-700" : "bg-rose-100 text-rose-700"
          )}>
            {trend > 0 ? '+' : ''}{trend}%
          </span>
        )}
      </div>
      
      <div>
        <p className="text-sm font-medium text-muted-foreground">{title}</p>
        <h3 className="text-2xl font-bold mt-1">
          {value}
          <span className="text-sm font-normal text-muted-foreground ml-1">{unit}</span>
        </h3>
      </div>
    </div>
  );
};

export default StatCard;

