# OpenShift təsadüfi UID ilə işlədir → qovluqlar root qrupuna yazıla bilən olmalıdır
FROM apache/kafka:3.9.0
USER root
RUN chgrp -R 0 /opt/kafka /etc/kafka /var/lib/kafka 2>/dev/null; chmod -R g=u /opt/kafka /etc/kafka /var/lib/kafka 2>/dev/null; true
USER 1000
