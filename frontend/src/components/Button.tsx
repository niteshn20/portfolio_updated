import React from 'react';
import { Link } from 'react-router-dom';
import { ButtonProps } from '../types';

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  to,
  href,
  onClick,
  className = '',
  ariaLabel,
  icon,
  external = false,
  type = 'button',
  disabled = false,
}) => {
  const combinedClassName = `btn btn-${variant} ${className}`.trim();

  if (to) {
    return (
      <Link to={to} className={combinedClassName} aria-label={ariaLabel}>
        <span>{children}</span>
        {icon && <span className="btn-icon">{icon}</span>}
      </Link>
    );
  }

  if (href) {
    return (
      <a
        href={href}
        className={combinedClassName}
        aria-label={ariaLabel}
        target={external ? '_blank' : undefined}
        rel={external ? 'noopener noreferrer' : undefined}
      >
        <span>{children}</span>
        {icon && <span className="btn-icon">{icon}</span>}
      </a>
    );
  }

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={combinedClassName}
      aria-label={ariaLabel}
    >
      <span>{children}</span>
      {icon && <span className="btn-icon">{icon}</span>}
    </button>
  );
};

export default Button;
