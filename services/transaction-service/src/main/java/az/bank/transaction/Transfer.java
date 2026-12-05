package az.bank.transaction;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;

@Entity
@Table(name = "transfers")
public class Transfer {
    @Id
    private String id;
    private String fromIban;
    private String toIban;
    private BigDecimal amount;
    private String status;
    private String reason;
    private Instant createdAt;

    protected Transfer() {}

    public Transfer(String id, String fromIban, String toIban, BigDecimal amount) {
        this.id = id; this.fromIban = fromIban; this.toIban = toIban; this.amount = amount;
        this.status = "PENDING"; this.createdAt = Instant.now();
    }

    public String getId() { return id; }
    public String getFromIban() { return fromIban; }
    public String getToIban() { return toIban; }
    public BigDecimal getAmount() { return amount; }
    public String getStatus() { return status; }
    public String getReason() { return reason; }
    public Instant getCreatedAt() { return createdAt; }
    public void finish(String status, String reason) { this.status = status; this.reason = reason; }
}
