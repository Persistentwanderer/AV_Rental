"""Invariant tests for Kubernetes manifests, Nginx configs, and site assets."""

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def render_kustomize(path: str) -> str:
    result = subprocess.run(
        ["kubectl", "kustomize", path],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


class TestDeploymentInvariants(unittest.TestCase):
    def test_framework_core_has_no_placeholder_app(self) -> None:
        artisan = ROOT / "framework-core" / "artisan"
        self.assertFalse(artisan.exists(), "Refusing fake framework-core/artisan placeholder")
        self.assertTrue((ROOT / "framework-core" / ".gitkeep").exists())

    def test_kustomize_ovh_mks_invariants(self) -> None:
        rendered = render_kustomize("k8s/overlays/ovh-mks")
        for expected in (
            "storageClassName: csi-cinder-high-speed",
            "value: /var/lib/postgresql/data/pgdata",
            "MAIL_MAILER: log",
            "APP_MAINTENANCE_DRIVER: cache",
            "APP_MAINTENANCE_STORE: redis",
            "APP_URL: https://rental-erp.zalfie.com",
            "host: rental-erp.zalfie.com",
            "kind: CronJob",
            "kind: PodDisruptionBudget",
            "kind: HorizontalPodAutoscaler",
            "cert-manager.io/cluster-issuer: letsencrypt-prod",
            "runAsNonRoot: true",
            "allowPrivilegeEscalation: false",
            "- bootstrap",
        ):
            self.assertIn(expected, rendered)

    def test_kustomize_standalone_website_invariants(self) -> None:
        rendered = render_kustomize("k8s/website")
        for expected in (
            "name: av-rental-website",
            "host: rental-erp.zalfie.com",
            "secretName: rental-erp-zalfie-tls",
            "cert-manager.io/cluster-issuer: letsencrypt-prod",
            "runAsNonRoot: true",
            "allowPrivilegeEscalation: false",
            "name: default-deny-all",
            "name: allow-website-ingress",
            "path: /healthz",
        ):
            self.assertIn(expected, rendered)

    def test_kustomize_managed_db_removes_in_cluster_stores(self) -> None:
        rendered = render_kustomize("k8s/overlays/ovh-managed-db")
        self.assertIn("DB_SSLMODE: require", rendered)
        self.assertIn("REDIS_SCHEME: tls", rendered)
        self.assertIn("- port: 20184", rendered)
        self.assertIn("- bootstrap", rendered)
        for forbidden in (
            "\n  name: postgres\n",
            "\n  name: redis\n",
            "\n  name: postgres-init-sql\n",
        ):
            self.assertNotIn(forbidden, rendered)

    def test_bootstrap_job_manifest_is_hardened(self) -> None:
        text = (ROOT / "k8s" / "jobs" / "bootstrap-job.yaml").read_text(encoding="utf-8")
        self.assertIn("app.kubernetes.io/component: bootstrap", text)
        self.assertIn("runAsNonRoot: true", text)
        self.assertIn("allowPrivilegeEscalation: false", text)
        self.assertIn("__SIGNALS_PHP_IMAGE__", text)

    def test_nginx_fixes_and_security_headers(self) -> None:
        conf = (ROOT / "docker" / "nginx" / "default.conf").read_text(encoding="utf-8")
        self.assertNotIn("try_files /index.php?$query_string =404;", conf)
        self.assertIn("rewrite ^ /index.php last;", conf)
        self.assertNotIn("alias /usr/share/nginx/trial/;", conf)
        self.assertIn("root /usr/share/nginx;", conf)
        self.assertGreaterEqual(conf.count("include /etc/nginx/snippets/security-headers.conf;"), 3)

        dist_conf = (ROOT / "docker" / "nginx" / "distribution.conf").read_text(encoding="utf-8")
        self.assertGreaterEqual(dist_conf.count("include /etc/nginx/snippets/security-headers.conf;"), 2)

    def test_json_configs_valid(self) -> None:
        for rel in (
            "docker/landing/config.example.json",
            "website/site-config.example.json",
            "website/site-config.json",
        ):
            data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict)

        landing = json.loads((ROOT / "docker/landing/config.example.json").read_text(encoding="utf-8"))
        for key in ("demoEmail", "demoPassword", "resetIntervalHours", "resetScheduleLabel", "loginUrl", "websiteUrl"):
            self.assertIn(key, landing)

        site = json.loads((ROOT / "website/site-config.example.json").read_text(encoding="utf-8"))
        for key in ("brandName", "tagline", "mode", "trialUrl", "repoUrl", "docsUrl", "waitlistUrl"):
            self.assertIn(key, site)

    def test_reset_script_clears_cache_after_up(self) -> None:
        script = (ROOT / "scripts" / "trial" / "reset-sandbox.sh").read_text(encoding="utf-8")
        up_idx = script.index("php artisan up")
        cache_clear_idx = script.index("php artisan cache:clear")
        self.assertLess(up_idx, cache_clear_idx, "cache:clear must run after artisan up when using Redis maintenance store")


if __name__ == "__main__":
    unittest.main()
