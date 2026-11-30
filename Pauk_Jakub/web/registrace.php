<?php
$zprava = "";

if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $jmeno = trim($_POST["jmeno"]);
    $heslo = $_POST["heslo"];
    $heslo2 = $_POST["heslo2"];

    if ($jmeno == "" || $heslo == "") {
        $zprava = "Vyplň jméno i heslo.";
    } elseif (strlen($jmeno) > 30) {
        $zprava = "Jméno může mít nejvýš 30 znaků.";
    } elseif (strlen($heslo) < 4) {
        $zprava = "Heslo musí mít aspoň 4 znaky.";
    } elseif ($heslo != $heslo2) {
        $zprava = "Hesla se neshodují.";
    } else {
        require "db.php";

        $dotaz = $db->prepare("SELECT id FROM hraci WHERE jmeno = ?");
        $dotaz->execute([$jmeno]);

        if ($dotaz->fetch()) {
            $zprava = "Toto jméno už je obsazené.";
        } else {
            $hash = password_hash($heslo, PASSWORD_DEFAULT);
            $dotaz = $db->prepare("INSERT INTO hraci (jmeno, heslo_hash) VALUES (?, ?)");
            $dotaz->execute([$jmeno, $hash]);
            $zprava = "Registrace proběhla. Teď se můžeš přihlásit.";
        }
    }
}
?>
<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="UTF-8">
    <title>Registrace – Penalty Simulator</title>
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
        <h1>Registrace</h1>

        <p class="zprava"><?php echo $zprava; ?></p>

        <form method="post">
            <label>Jméno
                <input type="text" name="jmeno" maxlength="30">
            </label>
            <label>Heslo
                <input type="password" name="heslo">
            </label>
            <label>Heslo znovu
                <input type="password" name="heslo2">
            </label>
            <button type="submit">Zaregistrovat</button>
        </form>
    </main>

    <footer>Jakub Pauk, IT4 – maturitní projekt</footer>
</body>
</html>
