const TOKEN_KEY = 'library_auth_token';
const USER_KEY = 'library_auth_user';

export function authInterceptor($q, $location, $window) {
  return {
    request(config) {
      const token = $window.localStorage.getItem(TOKEN_KEY);
      if (token && config.url && config.url.includes('/api')) {
        config.headers = config.headers || {};
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    responseError(rejection) {
      const url = rejection.config?.url || '';
      const isAuthSubmission = url.endsWith('/auth/login') || url.endsWith('/auth/register');
      if (rejection.status === 401 && !isAuthSubmission) {
        $window.localStorage.removeItem(TOKEN_KEY);
        $window.localStorage.removeItem(USER_KEY);
        if ($location.path() !== '/login' && $location.path() !== '/register') {
          $location.path('/login');
        }
      }
      return $q.reject(rejection);
    }
  };
}

authInterceptor.$inject = ['$q', '$location', '$window'];

export function AuthService($http, $q, $window) {
  const baseUrl = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '') + '/auth';
  let cachedToken = null;
  let cachedUser = null;

  function saveSession(data) {
    $window.localStorage.setItem(TOKEN_KEY, data.token);
    $window.localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    cachedToken = data.token;
    cachedUser = data.user;
    return data.user;
  }

  function clearSession() {
    $window.localStorage.removeItem(TOKEN_KEY);
    $window.localStorage.removeItem(USER_KEY);
    cachedToken = null;
    cachedUser = null;
  }

  function request(method, path, options = {}) {
    return $http({ method, url: baseUrl + path, ...options }).then(
      response => response.data,
      response => $q.reject(
        response.data?.error || 'The library server could not complete this request. Please try again.'
      )
    );
  }

  return {
    login(username, password) {
      return request('POST', '/login', { data: { username, password } }).then(saveSession);
    },
    register(username, password, displayName) {
      return request('POST', '/register', {
        data: { username, password, display_name: displayName || '' }
      }).then(saveSession);
    },
    logout() {
      const token = $window.localStorage.getItem(TOKEN_KEY);
      if (!token) {
        clearSession();
        return $q.resolve();
      }
      return request('POST', '/logout').finally(clearSession);
    },
    fetchMe() {
      return request('GET', '/me').then(data => {
        const token = $window.localStorage.getItem(TOKEN_KEY);
        if (token) {
          $window.localStorage.setItem(USER_KEY, JSON.stringify(data.user));
          cachedToken = token;
          cachedUser = data.user;
        }
        return data.user;
      });
    },
    isAuthenticated() {
      return Boolean($window.localStorage.getItem(TOKEN_KEY));
    },
    getUser() {
      const token = $window.localStorage.getItem(TOKEN_KEY);
      if (!token) {
        cachedToken = null;
        cachedUser = null;
        return null;
      }
      if (cachedToken === token && cachedUser) {
        return cachedUser;
      }
      try {
        cachedToken = token;
        cachedUser = JSON.parse($window.localStorage.getItem(USER_KEY) || 'null');
      } catch {
        cachedUser = null;
      }
      return cachedUser;
    },
    clearSession
  };
}

AuthService.$inject = ['$http', '$q', '$window'];
