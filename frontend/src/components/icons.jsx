function cn(...classes) {
  return classes.filter(Boolean).join(' ');
}

export function CheckCircleIcon({
  className,
  size = 18,
  strokeWidth = 1.8,
  ...rest
}) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      className={cn('shrink-0', className)}
      aria-hidden="true"
      {...rest}
    >
      <circle cx="12" cy="12" r="9" strokeWidth={strokeWidth} />
      <path
        d="M9 12l2 2 4-4"
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function XCircleIcon({
  className,
  size = 18,
  strokeWidth = 1.8,
  ...rest
}) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      className={cn('shrink-0', className)}
      aria-hidden="true"
      {...rest}
    >
      <circle cx="12" cy="12" r="9" strokeWidth={strokeWidth} />
      <path
        d="M9 9l6 6m0-6l-6 6"
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function UserIcon({ className, size = 18, strokeWidth = 1.8, ...rest }) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      stroke="currentColor"
      className={cn('shrink-0', className)}
      aria-hidden="true"
      {...rest}
    >
      <circle cx="12" cy="8" r="4" strokeWidth={strokeWidth} />
      <path
        d="M6 20c1.5-2.5 4-4 6-4s4.5 1.5 6 4"
        strokeWidth={strokeWidth}
        strokeLinecap="round"
      />
    </svg>
  );
}
