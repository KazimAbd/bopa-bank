package az.bank.transaction;

import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface TransferRepository extends JpaRepository<Transfer, String> {
    List<Transfer> findTop50ByOrderByCreatedAtDesc();
}
