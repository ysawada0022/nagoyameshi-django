let youbi_list = [7, 7, 7, 7, 7, 7, 7];
let element = document.getElementById('date-picker');
target = element.dataset.id.split(', ');
for(let i=0; i<target.length; i++){
    let val = 7;
    if(target[i] == '日'){val = 0}
    else if(target[i] == '月'){val = 1}
    else if(target[i] == '火'){val = 2}
    else if(target[i] == '水'){val = 3}
    else if(target[i] == '木'){val = 4}
    else if(target[i] == '金'){val = 5}
    else if(target[i] == '土'){val = 6}
    youbi_list[i] = val;
}

flatpickr("#date-picker", {
    locale: "ja",
    minDate: "today",
    dateFormat: "Y-m-d",
    disable: [
        (date) => date.getDay() === youbi_list[0],
        (date) => date.getDay() === youbi_list[1],
        (date) => date.getDay() === youbi_list[2],
        (date) => date.getDay() === youbi_list[3],
        (date) => date.getDay() === youbi_list[4],
        (date) => date.getDay() === youbi_list[5],
        (date) => date.getDay() === youbi_list[6],
    ]
});

// Get submit button
const reservation_button = document.getElementById('reservation-button');

// Event handler
reservation_button.onclick = () => {
    reservation_button.disable = true;
    document.reservation_form.submit();
};