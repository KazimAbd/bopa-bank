package az.bank.transaction;

import java.math.BigDecimal;

public final class Events {
    private Events() {}

    public record TransferRequested(String transferId, String fromIban, String toIban, BigDecimal amount) {}

    public record TransferResult(String transferId, String fromIban, String toIban, BigDecimal amount,
                                 String status, String reason) {}
}
