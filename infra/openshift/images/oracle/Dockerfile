FROM gvenzl/oracle-free:23-slim-faststart
USER root
# OpenShift təsadüfi UID ilə işləyir (qrup 0). chgrp setuid bitlərini silir → ORA-12547.
# Ona görə: setuid rejimlərini yadda saxla, qrupu 0 et, rejimləri bərpa et,
# Oracle-ın OS qruplarını (dba, oinstall...) gid 0-a yönəlt ki, "/ as sysdba" işləsin.
RUN find /opt/oracle -xdev -perm /6000 -type f -exec stat -c '%a %n' {} \; > /tmp/suid && \
    chgrp -R 0 /opt/oracle && chmod -R g=u /opt/oracle && \
    while read m f; do chmod "$m" "$f"; done < /tmp/suid && \
    sed -i -E 's/^(dba|oinstall|oper|backupdba|dgdba|kmdba|racdba):x:[0-9]+:/\1:x:0:/' /etc/group && \
    chmod g+w /etc/passwd && \
    printf '#!/bin/bash\nif ! whoami >/dev/null 2>&1; then sed -i "/^oracle:/d" /etc/passwd; echo "oracle:x:$(id -u):0::/home/oracle:/bin/bash" >> /etc/passwd; fi\nexec container-entrypoint.sh "$@"\n' > /usr/local/bin/ocp-entry.sh && \
    chmod 755 /usr/local/bin/ocp-entry.sh && cat /tmp/suid
USER 54321
ENTRYPOINT ["/usr/local/bin/ocp-entry.sh"]
