package az.bank.notification;

import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
import java.time.Instant;

@Document("notifications")
public record Notification(@Id String id, String transferId, String iban, String message, Instant createdAt) {}
