# Tətbiq konfiqurasiyası (GitOps)

Hər tətbiq üçün `<tətbiq-adı>.yaml` faylı = bir ConfigMap (`<tətbiq-adı>-config`).
Pipeline (deploy job) bu qovluqdakı hər faylı `oc apply` edir və dəyərləri deployment-ə env kimi verir.

Nümunə `account-service.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: account-service-config
data:
  DAILY_LIMIT: "500"
```

Konfiq dəyişmək = bu faylı PR ilə dəyişmək. Serverdə əl ilə `oc set env` etmirik.
