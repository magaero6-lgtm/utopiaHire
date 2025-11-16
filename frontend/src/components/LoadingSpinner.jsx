function LoadingSpinner({ message = 'Loading...' }) {
  return (
    <div className="flex items-center justify-center gap-2 text-sm text-slate-500">
      <span className="h-3 w-3 animate-spin rounded-full border-2 border-brand-500 border-t-transparent" />
      {message}
    </div>
  );
}

export default LoadingSpinner;
