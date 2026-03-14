<?php

$phase = "";

if(isset($_POST['day'])){

    $day = $_POST['day'];

    if($day >= 1 && $day <= 5){
        $phase = "Menstrual Phase";
    }
    elseif($day >= 6 && $day <= 13){
        $phase = "Follicular Phase";
    }
    elseif($day == 14){
        $phase = "Ovulation Phase";
    }
    elseif($day >= 15 && $day <= 28){
        $phase = "Luteal Phase";
    }
    else{
        $phase = "Invalid Day";
    }
}

?>

<!DOCTYPE html>
<html>
<head>
<title>Menstrual Cycle Phase</title>
</head>

<body>

<h2>Menstrual Health Cycle Tracker</h2>

<form method="post">

Enter Cycle Day (1-28):  
<input type="number" name="day" required>

<br><br>

<input type="submit" value="Check Phase">

</form>

<br>

<?php
if($phase != ""){
    echo "<h3>Current Phase: ".$phase."</h3>";
}
?>

</body>
</html>