# Code file for Bergen Parkour admin projects

## Project 1: PDF-lønnslipp input
Purpose:  make the generation of payslips faster and more easier to change

### JSON Input file standards

#### Personell
Is both the input and output standard as it will be used to store previous payment info

All dates are in the YYYY-MM-DD format

- `personell` (array, required): Array conatining all people
    - (object, required): Information about a single person
        - `name` (string, required): Name of person
        - `lastName` (string, required): Last name of person
        - `dateOfBirth`(string, required): Birthday of person
        - `konto` (string, required): account number
        - `bruttoLonnAr`(integer, required): how much they've been paid so far this year
        - `skattAr` (integer, required): how much taxes they've paid so far this year
        - Optional fields used when it's the output file
        - `bruttoLonnDag` (integer, optional): how much they got paid this time
        - `skattDag` (integer, optional): how much they paid in taxes this time
        - `datoUtbetalt`(string, optional): when this was paid out.
        - `arbeid` (array, optional): an array containing all the hours they were paid for as objects
            - (object, required when array exists): work entry
                - `periodeFra` (string, required): start date of period they're gettign paid for
                - `periodeTil` (string, required): end date of period they're getting paid for
                - `sted` (string, required): where the work took place
                - `gruppe` (string, required):  what kind of class they were teaching
                - `rolle` (string, required): what role they had
                - `timer` (number, required): how many hours they worked
                - `sats`(integer, required): how much they are getting paid for each hour

#### Other information

- (array, required): other necessary information
    - `stedAlternativer` (array, required): all the places there are acitvities
        - `sted`(string, required): the place the activity takes place
    - `gruppeAlternativer` (array, required): the various groups being taught
        - `gruppe`(string, required): group being taught
    - `rolleAlternativer` (array, required): the various roles the employee can have
        - `rolle`(string, required): the role a person can have
    - `satsAlternativer`(array, required): the different payment scales
        - `sats`(integer, required): amount they get paid