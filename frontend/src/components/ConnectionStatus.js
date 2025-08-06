import React from 'react';
import { Wifi, WifiOff, Loader } from 'lucide-react';

const ConnectionStatus = ({ status }) => {
  const getStatusConfig = () => {
    switch (status) {
      case 'connected':
        return {
          icon: <Wifi size={16} />,
          text: 'Connected',
          className: 'connected'
        };
      case 'connecting':
        return {
          icon: <Loader size={16} className="animate-spin" />,
          text: 'Connecting...',
          className: 'connecting'
        };
      case 'disconnected':
        return {
          icon: <WifiOff size={16} />,
          text: 'Disconnected',
          className: 'disconnected'
        };
      default:
        return {
          icon: <WifiOff size={16} />,
          text: 'Unknown',
          className: 'disconnected'
        };
    }
  };

  const config = getStatusConfig();

  return (
    <div className={`connection-status ${config.className}`}>
      {config.icon}
      <span>{config.text}</span>
    </div>
  );
};

export default ConnectionStatus;