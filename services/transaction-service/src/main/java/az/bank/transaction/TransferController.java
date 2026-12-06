package az.bank.transaction;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.DecimalMin;
import org.springframework.http.HttpStatus;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping("/api/transfers")
public class TransferController {
    private final TransferRepository repo;
    private final KafkaTemplate<String, Object> kafka;

    public TransferController(TransferRepository repo, KafkaTemplate<String, Object> kafka) {
        this.repo = repo; this.kafka = kafka;
    }

    public record NewTransfer(@NotBlank String fromIban, @NotBlank String toIban, @DecimalMin("1.00") BigDecimal amount) {}

    @GetMapping
    public List<Transfer> recent() { return repo.findTop50ByOrderByCreatedAtDesc(); }

    @PostMapping
    @ResponseStatus(HttpStatus.ACCEPTED)
    public Transfer create(@Valid @RequestBody NewTransfer t) {
        var tr = repo.save(new Transfer(UUID.randomUUID().toString(), t.fromIban(), t.toIban(), t.amount()));
        kafka.send("transfer.requested", tr.getId(),
                new Events.TransferRequested(tr.getId(), tr.getFromIban(), tr.getToIban(), tr.getAmount()));
        return tr;
    }

    @KafkaListener(topics = "transfer.result", groupId = "transaction-service")
    public void onResult(Events.TransferResult r) {
        repo.findById(r.transferId()).ifPresent(tr -> {
            tr.finish(r.status(), r.reason());
            repo.save(tr);
        });
    }
}
