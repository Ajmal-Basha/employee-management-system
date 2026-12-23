import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { UserRole } from '../models/auth';
import { Auth } from '../services/auth';

export const roleGuard: CanActivateFn = (route, state) => {
  const auth = inject(Auth);
  const router = inject(Router);
  const allowedRoles = (route.data['roles'] ?? []) as readonly UserRole[];
  const currentUser = auth.currentUser();

  if (!currentUser) {
    return router.createUrlTree(['/login'], {
      queryParams: { returnUrl: state.url },
    });
  }

  if (
    allowedRoles.length === 0 ||
    allowedRoles.includes(currentUser.role)
  ) {
    return true;
  }

  const fallbackRoute =
    typeof route.data['fallbackRoute'] === 'string'
      ? route.data['fallbackRoute']
      : '/dashboard';
  return router.createUrlTree([fallbackRoute]);
};
