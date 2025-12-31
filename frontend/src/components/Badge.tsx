import React from 'react';

interface BadgeProps {
  children: React.ReactNode;
  variant?: 'primary' | 'success' | 'warning' | 'error' | 'default';
  className?: string;
  onClick?: () => void;
}

export default function Badge({ children, variant = 'default', className = '', onClick }: BadgeProps) {
  const variantClass = {
    primary: 'badge-primary',
    success: 'badge-success',
    warning: 'badge-warning',
    error: 'badge-error',
    default: 'badge-primary',
  }[variant];

  // If onClick is provided, make it interactive
  const interactiveClass = onClick ? 'cursor-pointer hover:opacity-80' : '';

  return (
    <span 
      className={`badge ${variantClass} ${interactiveClass} ${className}`}
      onClick={onClick}
    >
      {children}
    </span>
  );
}
