import PropTypes from 'prop-types';

function SkeletonLoader({ rows = 3, width = '100%', height = '20px' }) {
  return (
    <div className="space-y-3 animate-pulse">
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className="bg-gradient-to-r from-slate-200 via-slate-100 to-slate-200 dark:from-slate-700 dark:via-slate-600 dark:to-slate-700 rounded-lg"
          style={{ width, height }}
        />
      ))}
    </div>
  );
}

SkeletonLoader.propTypes = {
  rows: PropTypes.number,
  width: PropTypes.string,
  height: PropTypes.string,
};

SkeletonLoader.defaultProps = {
  rows: 3,
  width: '100%',
  height: '20px',
};

export default SkeletonLoader;
