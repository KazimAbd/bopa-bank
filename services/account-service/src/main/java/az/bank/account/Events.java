package az.bank.account;

import java.math.BigDecimal;

/** Kafka hadisələri (transaction-service ilə eyni JSON). */
public final class Events {
    private Events() {}

    public record TransferRequested(String transferId, String fromIban, String toIban, BigDecimal amount) {}

    public record TransferResult(String transferId, String fromIban, String toIban, BigDecimal amount,
                                 String status, String reason) {}
}
