package az.bank.account;

import java.math.BigDecimal;

/** Gündəlik limit qaydası (BANK-2). Limit DAILY_LIMIT mühit dəyişənindən gəlir. */
public final class DailyLimit {
    private DailyLimit() {}

    /** Bu gün artıq göndərilib + yeni məbləğ limiti keçirmi? */
    public static boolean exceeds(BigDecimal sentToday, BigDecimal amount, BigDecimal limit) {
        return sentToday.add(amount).compareTo(limit) > 0;
    }
}
