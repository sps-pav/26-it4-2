<?php
session_start();
$zprava = "";

if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $jmeno = trim($_POST["jmeno"]);
    $heslo = $_POST["heslo"];

    require "db.php";

    $dotaz = $db->prepare("SELECT id, heslo_hash FROM hraci WHERE jmeno = ?");
    $dotaz->execute([$jmeno]);
    $hrac = $dotaz->fetch();

    if ($hrac && password_verify($heslo, $hrac["heslo_hash"])) {
        $_SESSION["hrac_id"] = $hrac["id"];
        $_SESSION["jmeno"] = $jmeno;
    } else {
        $zprava = "Špatné jméno nebo heslo.";
    }
}
?>
<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="UTF-8">
    <title>Přihlášení – Penalty Simulator</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <!-- navigace: stejná na všech stránkách -->
    <nav>
        <a href="index.html">Úvod</a>
        <a href="pravidla.html">Pravidla</a>
        <a href="vysledky.html">Výsledky</a>
        <a href="autor.html">Autor</a>
        <a href="registrace.php">Registrace</a>
        <a href="prihlaseni.php">Přihlášení</a>
    </nav>

    <!-- obsah stránky -->
    <main>
        <h1>Přihlášení</h1>

        <?php if (isset($_SESSION["jmeno"])) { ?>
            <p>Jsi přihlášený jako <b><?php echo htmlspecialchars($_SESSION["jmeno"]); ?></b>.</p>
            <p><a href="odhlaseni.php">Odhlásit se</a></p>
        <?php } else { ?>
            <p class="zprava"><?php echo $zprava; ?></p>

            <form method="post">
                <label>Jméno
                    <input type="text" name="jmeno" maxlength="30">
                </label>
                <label>Heslo
                    <input type="password" name="heslo">
                </label>
                <button type="submit">Přihlásit</button>
            </form>
        <?php } ?>
    </main>

    <footer>Jakub Pauk, IT4 – maturitní projekt</footer>
</body>
</html>
