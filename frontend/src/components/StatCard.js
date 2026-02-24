import React from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';

export const StatCard = ({ title, value, growth, icon: Icon, trend = 'up', color = 'primary', testId }) => {
  const isPositive = trend === 'up';
  const TrendIcon = isPositive ? TrendingUp : TrendingDown;

  return (
    <div 
      className="rounded-lg border bg-card text-card-foreground shadow-sm hover:shadow-md transition-shadow duration-200 p-6"
      data-testid={testId}
    >
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-muted-foreground uppercase tracking-wider">{title}</p>
          <p className="text-3xl font-bold tracking-tight mt-2" data-testid={`${testId}-value`}>{value}</p>
          
          {growth !== undefined && (
            <div className={`flex items-center gap-1 mt-2 text-sm font-medium ${
              isPositive ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'
            }`}>
              <TrendIcon className="w-4 h-4" />
              <span data-testid={`${testId}-growth`}>{Math.abs(growth)}% this month</span>
            </div>
          )}
        </div>
        
        {Icon && (
          <div className={`p-3 rounded-lg bg-${color}/10`}>
            <Icon className={`w-6 h-6 text-${color}`} />
          </div>
        )}
      </div>
    </div>
  );
};