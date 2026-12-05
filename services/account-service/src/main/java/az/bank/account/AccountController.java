package az.bank.account;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.PositiveOrZero;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.math.BigDecimal;
import java.util.List;

@RestController
@RequestMapping("/api/accounts")
public class AccountController {
    private final AccountRepository repo;

    public AccountController(AccountRepository repo) { this.repo = repo; }

    public record NewAccount(@NotBlank String iban, @NotBlank String owner, @NotBlank String currency,
                             @PositiveOrZero BigDecimal balance) {}

    @GetMapping
    public List<Account> all() { return repo.findAll(); }

    @GetMapping("/{iban}")
    public Account one(@PathVariable String iban) {
        return repo.findById(iban).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Account create(@Valid @RequestBody NewAccount a) {
        return repo.save(new Account(a.iban(), a.owner(), a.currency(), a.balance()));
    }
}
