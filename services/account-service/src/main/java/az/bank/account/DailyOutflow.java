package az.bank.account;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDate;

/** Bir hesabın bir gündə göndərdiyi köçürmələrin cəmi (BANK-2). */
@Entity
@Table(name = "daily_outflow")
public class DailyOutflow {
    @Id
    private String id; // iban:yyyy-mm-dd
    private String iban;
    private LocalDate day;
    private BigDecimal total;

    protected DailyOutflow() {}

    public DailyOutflow(String iban, LocalDate day) {
        this.id = key(iban, day); this.iban = iban; this.day = day; this.total = BigDecimal.ZERO;
    }

    public static String key(String iban, LocalDate day) { return iban + ":" + day; }

    public BigDecimal getTotal() { return total; }
    public void add(BigDecimal amount) { this.total = this.total.add(amount); }
}
