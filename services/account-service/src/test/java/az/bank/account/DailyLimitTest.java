package az.bank.account;

import org.junit.jupiter.api.Test;
import java.math.BigDecimal;
import static org.junit.jupiter.api.Assertions.*;

class DailyLimitTest {
    private static final BigDecimal LIMIT = new BigDecimal("500");

    @Test void underLimitPasses()   { assertFalse(DailyLimit.exceeds(new BigDecimal("100"), new BigDecimal("300"), LIMIT)); }
    @Test void exactlyLimitPasses() { assertFalse(DailyLimit.exceeds(new BigDecimal("400"), new BigDecimal("100"), LIMIT)); }
    @Test void overLimitFails()     { assertTrue(DailyLimit.exceeds(new BigDecimal("450"), new BigDecimal("100"), LIMIT)); }
}
