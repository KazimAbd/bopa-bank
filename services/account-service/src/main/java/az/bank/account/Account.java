package az.bank.account;

import jakarta.persistence.*;
import java.math.BigDecimal;

@Entity
@Table(name = "accounts")
public class Account {
    @Id
    private String iban;
    private String owner;
    private String currency;
    private BigDecimal balance;

    protected Account() {}

    public Account(String iban, String owner, String currency, BigDecimal balance) {
        this.iban = iban; this.owner = owner; this.currency = currency; this.balance = balance;
    }

    public String getIban() { return iban; }
    public String getOwner() { return owner; }
    public String getCurrency() { return currency; }
    public BigDecimal getBalance() { return balance; }
    public void setBalance(BigDecimal balance) { this.balance = balance; }
}
