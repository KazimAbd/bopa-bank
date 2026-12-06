package az.bank.account;

import org.springframework.data.jpa.repository.JpaRepository;

public interface DailyOutflowRepository extends JpaRepository<DailyOutflow, String> {}
