package az.bank.account;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.ZoneId;

/** transfer.requested → balansları dəyişir → transfer.result */
@Component
public class TransferListener {
    private static final Logger log = LoggerFactory.getLogger(TransferListener.class);
    private final AccountRepository repo;
    private final KafkaTemplate<String, Object> kafka;
    private final DailyOutflowRepository outflows;
    private final BigDecimal dailyLimit;

    public TransferListener(AccountRepository repo, KafkaTemplate<String, Object> kafka, DailyOutflowRepository outflows,
                            @Value("${bank.daily-limit}") BigDecimal dailyLimit) {
        this.repo = repo; this.kafka = kafka; this.outflows = outflows; this.dailyLimit = dailyLimit;
        log.info("Gündəlik limit: {} AZN", dailyLimit);
    }

    @Transactional
    @KafkaListener(topics = "transfer.requested", groupId = "account-service")
    public void onTransfer(Events.TransferRequested e) {
        var from = repo.findById(e.fromIban()).orElse(null);
        var to = repo.findById(e.toIban()).orElse(null);
        String status = "COMPLETED", reason = null;
        var today = LocalDate.now(ZoneId.of("Asia/Baku"));
        var outflow = outflows.findById(DailyOutflow.key(e.fromIban(), today)).orElse(new DailyOutflow(e.fromIban(), today));
        if (from == null || to == null) {
            status = "FAILED"; reason = "Hesab tapılmadı";
        } else if (from.getBalance().compareTo(e.amount()) < 0) {
            status = "FAILED"; reason = "Balans kifayət deyil";
        } else if (DailyLimit.exceeds(outflow.getTotal(), e.amount(), dailyLimit)) {
            status = "FAILED"; reason = "Gündəlik limit aşıldı (" + dailyLimit + " AZN)";
        } else {
            from.setBalance(from.getBalance().subtract(e.amount()));
            to.setBalance(to.getBalance().add(e.amount()));
            outflow.add(e.amount());
            outflows.save(outflow);
        }
        log.info("Transfer {} {} -> {} {}: {}", e.transferId(), e.fromIban(), e.toIban(), e.amount(), status);
        kafka.send("transfer.result", e.transferId(),
                new Events.TransferResult(e.transferId(), e.fromIban(), e.toIban(), e.amount(), status, reason));
    }
}
