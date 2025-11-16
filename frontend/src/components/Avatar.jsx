import PropTypes from 'prop-types';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

let FILE_BASE_URL = API_BASE_URL.replace(/\/?api\/?$/, '');
try {
  const url = new URL(API_BASE_URL);
  const trimmedPath = url.pathname.replace(/\/?api\/?$/, '/');
  const normalizedPath =
    trimmedPath === '/' ? '' : trimmedPath.replace(/\/$/, '');
  FILE_BASE_URL = `${url.origin}${normalizedPath}`;
} catch (error) {
  // Fallback to simple replacement when base URL is not a valid absolute URL.
}

function resolveAvatarUrl(path) {
  if (!path) return null;
  if (/^https?:\/\//i.test(path)) {
    return path;
  }
  return `${FILE_BASE_URL}/${path.replace(/^\/+/, '')}`;
}

function Avatar({ user = null, size = 'md', className = '' }) {
  const sizeClasses = {
    sm: 'w-6 h-6 text-xs',
    md: 'w-8 h-8 text-sm',
    lg: 'w-12 h-12 text-base',
  };

  const getInitials = () => {
    if (user?.first_name && user?.last_name) {
      return `${user.first_name[0]}${user.last_name[0]}`.toUpperCase();
    }
    if (user?.first_name) {
      return user.first_name[0].toUpperCase();
    }
    return 'U';
  };

  const getAvatarColor = () => {
    const colors = [
      'bg-blue-500',
      'bg-purple-500',
      'bg-pink-500',
      'bg-green-500',
      'bg-orange-500',
      'bg-red-500',
      'bg-indigo-500',
      'bg-cyan-500',
    ];

    const userIdHash = (user?.id || 0) % colors.length;
    return colors[userIdHash];
  };

  return (
    <div
      className={`${sizeClasses[size]} rounded-full flex items-center justify-center text-white font-bold ${getAvatarColor()} shadow-sm flex-shrink-0 ${className}`}
      title={user?.first_name || 'User'}
    >
      {user?.profile_picture_url ? (
        <img
          src={resolveAvatarUrl(user.profile_picture_url)}
          alt={user?.first_name || 'User'}
          className="w-full h-full rounded-full object-cover"
        />
      ) : (
        getInitials()
      )}
    </div>
  );
}

Avatar.propTypes = {
  user: PropTypes.shape({
    id: PropTypes.number,
    first_name: PropTypes.string,
    last_name: PropTypes.string,
    profile_picture_url: PropTypes.string,
  }),
  size: PropTypes.oneOf(['sm', 'md', 'lg']),
  className: PropTypes.string,
};

export default Avatar;
