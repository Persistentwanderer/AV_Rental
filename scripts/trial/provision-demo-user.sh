#!/bin/sh
# Create or update the restricted non-admin demo user for the public trial sandbox.
# Set TRIAL_DEMO_USER_COMMAND to override once upstream CLI flags are verified.
set -eu

app_path=/var/www/signals

if [ ! -f "$app_path/artisan" ]; then
    echo "ERROR: Signals source is missing ($app_path/artisan not found)." >&2
    exit 1
fi

: "${ADMIN_EMAIL:?ADMIN_EMAIL is required}"
: "${TRIAL_DEMO_EMAIL:?TRIAL_DEMO_EMAIL is required}"
: "${TRIAL_DEMO_NAME:=Trial Visitor}"
: "${TRIAL_DEMO_PASSWORD:?TRIAL_DEMO_PASSWORD is required}"
: "${TRIAL_DEMO_ROLE:=operator}"

if [ "$TRIAL_DEMO_EMAIL" = "$ADMIN_EMAIL" ]; then
    echo "ERROR: TRIAL_DEMO_EMAIL must differ from ADMIN_EMAIL." >&2
    echo "Refusing to share or overwrite the administrator account in the public sandbox." >&2
    exit 1
fi

cd "$app_path"

if [ -n "${TRIAL_DEMO_USER_COMMAND:-}" ]; then
    echo "Running configured TRIAL_DEMO_USER_COMMAND..."
    exec sh -c "$TRIAL_DEMO_USER_COMMAND"
fi

echo "Provisioning restricted non-admin demo user ($TRIAL_DEMO_EMAIL)..."
php <<'PHP'
<?php
declare(strict_types=1);

require __DIR__ . '/vendor/autoload.php';

$app = require __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Schema;

$email = getenv('TRIAL_DEMO_EMAIL');
$adminEmail = getenv('ADMIN_EMAIL');
$name = getenv('TRIAL_DEMO_NAME') ?: 'Trial Visitor';
$password = getenv('TRIAL_DEMO_PASSWORD');
$role = getenv('TRIAL_DEMO_ROLE') ?: 'operator';

if (!$email || !$password) {
    fwrite(STDERR, "ERROR: TRIAL_DEMO_EMAIL and TRIAL_DEMO_PASSWORD must be set.\n");
    exit(1);
}

if (strcasecmp($email, (string) $adminEmail) === 0) {
    fwrite(STDERR, "ERROR: Demo user email must not match ADMIN_EMAIL.\n");
    exit(1);
}

$userClass = config('auth.providers.users.model', 'App\\Models\\User');
if (!class_exists($userClass)) {
    fwrite(STDERR, "ERROR: User model class {$userClass} not found.\n");
    exit(1);
}

$user = $userClass::query()->firstOrNew(['email' => $email]);
$user->name = $name;
$user->password = Hash::make($password);

$table = $user->getTable();
if (Schema::hasColumn($table, 'email_verified_at')) {
    $user->email_verified_at = now();
}

// Explicitly keep elevated flags disabled on the shared public demo account.
foreach (['is_admin', 'is_owner', 'is_super_admin'] as $flag) {
    if (Schema::hasColumn($table, $flag)) {
        $user->{$flag} = false;
    }
}

$user->save();

// Enforce non-admin role assignment if role support is installed.
if (method_exists($user, 'syncRoles') && Schema::hasTable('roles')) {
    $roleClass = config('permission.models.role', 'Spatie\\Permission\\Models\\Role');
    if (class_exists($roleClass) && $roleClass::query()->where('name', $role)->exists()) {
        $user->syncRoles([$role]);
        fwrite(STDOUT, "Assigned non-admin role '{$role}' to {$email}.\n");
    } else {
        fwrite(STDERR, "WARNING: Role '{$role}' was not found; verify exact Signals role name after framework-core release.\n");
    }
} else {
    fwrite(STDOUT, "INFO: No role sync method detected; verify Signals authorization model after framework-core release.\n");
}

// Double-check elevated flags remain false.
foreach (['is_admin', 'is_owner', 'is_super_admin'] as $flag) {
    if (Schema::hasColumn($table, $flag) && !empty($user->fresh()->{$flag})) {
        fwrite(STDERR, "ERROR: Refusing to complete; {$flag} remained true for {$email}.\n");
        exit(1);
    }
}

fwrite(STDOUT, "Demo user {$email} provisioned safely without admin privileges.\n");
PHP
