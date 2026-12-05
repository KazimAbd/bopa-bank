package az.bank.notification;

import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;

@RestController
@RequestMapping("/api/notifications")
public class NotificationService {
    public record TransferResult(String transferId, String fromIban, String toIban, BigDecimal amount,
                                 String status, String reason) {}

    private final NotificationRepository repo;

    public NotificationService(NotificationRepository repo) { this.repo = repo; }

    @GetMapping
    public List<Notification> recent() { return repo.findTop50ByOrderByCreatedAtDesc(); }

    @KafkaListener(topics = "transfer.result", groupId = "notification-service")
    public void onResult(TransferResult r) {
        var now = Instant.now();
        if ("COMPLETED".equals(r.status())) {
            repo.save(new Notification(null, r.transferId(), r.fromIban(), "Hesabınızdan " + r.amount() + " köçürüldü", now));
            repo.save(new Notification(null, r.transferId(), r.toIban(), "Hesabınıza " + r.amount() + " daxil oldu", now));
        } else {
            repo.save(new Notification(null, r.transferId(), r.fromIban(), "Köçürmə alınmadı: " + r.reason(), now));
        }
    }
}
