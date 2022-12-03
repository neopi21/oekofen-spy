<<<<<<< HEAD
## Name
Oekofen-Spy

## Description
python script fetches JSON from pellet heating system Oekofen. 
Data is sent to influx and dashboards are made with grafana.
Oekofen pellet stove heating systems are available in different equipment variants. Options can be the number of heating circuits, circulation pumps, solar systems with/without yield measurement, fresh water stations and more. They even may be connected to your Fronius solar inverter.

The Pelletronic-Touch heating control supports various energy saving options such as various eco modes and a weather forecast. There are also many parameters that can be set by the installer or the customer.

Often users changes do not result in what user had in mind. An assessment is difficult and usually takes place through time-consuming subjective observation.

With the help of Oekofen-Spy, graphic evaluations can support this. Goals would be:

- fewer ignitions per day,
- longer runtimes of the burner at 100% load,
- available hot water uring desired time,
- a maximum yield from solar thermal energy.

Just as a hint, solar thermal likes cold water! In other words, if the sun hits the solar panels at 10:00 a.m., the buffer should have cooled down as much as possible. Then solar energy can be transferred into the buffer as heat.

Using the graphic representation of storage tank temperatures bottom, middle and top helps a lot in understanding the affect of your changes. It is also easy to see when and why the target temperatures are set high and a burner request is made.

Ökofen-Spy accesses the live data from the heating system and shows the status of the system components.


## Visuals
![gauges](/media/oekofen-spy_Gauges_Schnellanzeige.png "fast information by gauges")
![states](/media/oekofen-spy_Zustaende_Tabelle.png "actual states")
![solar energy](/media/oekofen-spy_Temperaturverläufe_Kollektor.png "boiler bottom and panel temp")
![solar yield](/media/oekofen-spy_Solarertrag_AzimutKurve.png "azimut and solar yield")
![solar history](/media/oekofen-spy_14Tage_Solarhistorie.png "solar yield history")
![modulation](/media/oekofen-spy_oekofen_Laufzeit_summe.png "modulation level and runtime")
![stirling info](/media/oekofen-spy_Stirling_Zusatzinfo.png "additional info if stirling in action")
![runtime and starts](/media/Oekofen-Spy_Laufzeit_Start_Diff.png "starts in period")
added csv support:
![feeding time](/media/Oekofen-Spy_Einschubzeit_csv.png "add values from daily .csv file")


## Installation
Using a RaspberryPi 3B+ is more powerful as needed.


**ATTENTION:**
 Touch V3.10c and V3.10d only works if language is set to english. This avoids german Umlaut ÄÖÜß in JSON-File. 


- **Install influxdb** with `sudo apt install influxdb`. 
- `sudo apt install influxdb-client` for terminal support
- configure influxdb with user = "pellematic",password = "smart" and dbname = "oekofen"

**enter `influx` in terminal**
```
create database oekofen
use oekofen
create user pellematic with password 'smart' with all privileges
grant all privileges on oekofen to pellematic
```

- **Install Grafana for Pi** 
```
wget -q -O - https://packages.grafana.com/gpg.key | sudo apt-key add -
echo "deb https://packages.grafana.com/oss/deb stable main" | sudo tee -a /etc/apt/sources.list.d/grafana.list
sudo apt-get update
sudo apt-get install -y grafana
sudo /bin/systemctl enable grafana-server
sudo /bin/systemctl start grafana-server

HINT: sudo apt-get install -y grafana=9.0.8 (if using 32bit operating system)

```
- and setup data source influxdb. 
- Import Grafana-Plugin 'sun and moon' as data source before importing dashboard
- Import the Oekofen-spyxxx.json dashboard.
- enhance your python3.x installation with 

-- `sudo apt-get install python3-influxdb`


### Install Grafana

To access data source settings, hover your mouse over the Configuration (gear) icon, then click Data sources, and then click the data source InfluxDB (InfluxQL)

- Name is the data source name. This is how you refer to the data source in panels and queries. We recommend something like InfluxDB.
- Default data source means that it will be pre-selected for new panels.
- URL	The HTTP protocol, IP address and port of your InfluxDB API. 
- InfluxDB API port is by default 8086. So please retype http://localhost:8086
- Database	same as above, name it oekofen
- User	The username you use to sign into InfluxDB, as above, user is 'pellematic'.
- Password	The password as above, it is 'smart'.
- HTTP mode, default is GET.

## Usage
please use the python script oekofen2influx.py from folder python3!

**edit your /etc/crontab:**

`*/4 *  * * * pi   /usr/bin/python /home/pi/oekofen2influx.py`

modify the python script to access your Heater-IP and JSON password:

`json_quelle = "http://192.168.22.189:4321/xxxx/all"`

## Backup
**to back up your influx database using usb-stick and crontab:**

`0 3   * * *  pi    /usr/bin/influxd backup -portable /media/tosh32/oekofenspy_influxdb_'date +\%Y-\%m-\%d'/`

please replace ' with back tics `

This saves your influx databases in a folder including the date in its name.

**You may create an image of your installation and send it to your NAS like this:**

```
sudo mkdir /media/qnap
sudo mount 192.168.xx.xxx:/Public /media/qnap
sudo dd if=/dev/mmcblk0 of=/media/qnap/oekofenspy.img bs=4M status=progress
```


## Calculations
newer stoves do have json parameter for pellets consumption and pellets storage. Mine are several years old, so i'm doing calculations based on runtime and power/kWh.
The crontab starts the python script every 4 minutes. So i get 1 value representing a duration of 4 minutes. For me its fine, if you want to have more detailled info, just fire it up everey 2 minutes. If done so, replace 4 with 2 in your dashboard formulas.
My stoves are 7.8kW and exactly whats calculated for the buildings. So, if it runs, it always runs with 100% modulation. 

![consumption emission](/media/oekofen-spy_calculations.png "how to calculate emission and consumption")

#### To calculate the runtime use this formula:

`SELECT non_negative_derivative(count("pe1_L_modulation"), 1m) *4 FROM "4Weeks"."heizung" WHERE "pe1_L_modulation" >10 AND  $timeFilter GROUP BY time(1m)`

This collects each measure having a value higher than 10 from modulation. It is multiplicated by 4 due to a value every 4 minutes.

#### To calculate the pellets consumption:

`SELECT non_negative_derivative(count("pe1_L_modulation"), 1m) *4/60*7.8/4.9 FROM "4Weeks"."heizung" WHERE "pe1_L_modulation" >10 AND  $timeFilter GROUP BY time(1m)`

Same base as above. The runtime is given in minutes, so it's divided by 60 to get runtime in hours. This runtime in h is multiplicated by power 7.8kW and Pellets with 4.9kWh/kg. As an example, your stove with 8kW running 3h by 100% equals 24kWh. This divided by 4.9kWh/kg equals ~5kg pellets consumption.

#### To calculate emmissions CO2

`SELECT non_negative_derivative(count("pe1_L_modulation"), 1m) *4/60 * 7.8 * 9  FROM "4Weeks"."heizung" WHERE "pe1_L_modulation" >10 AND  $timeFilter GROUP BY time(1m)`

Same base as above, runtime in hours ist multiplicated by Power 7.8kW and 9g/kWh as mentioned by SIR 2007.

#### To calculate dust / particular matter 

`SELECT non_negative_derivative(count("pe1_L_modulation"), 1m) *4/60*7.8*0.05 FROM "4Weeks"."heizung" WHERE "pe1_L_modulation" >10 AND  $timeFilter GROUP BY time(1m)`

My stove is a condensing version coupled to floor heating system. So i'm calculating with 0.05g/kWh particular matter. 

#### to calculate the amount spent for pellets used 

just multiply your pellets consumption by price you paid for.

`SELECT non_negative_derivative(count("pe1_L_modulation"), 1m) *4/60 * 7.8 / 4.9 * 0.213 FROM "4Weeks"."heizung" WHERE "pe1_L_modulation" >10 AND  $timeFilter GROUP BY time(1m)`

### analyzing critical situations
![powerusage](/media/Oekofen-Spy_Leistungsabfluss_HK2.png "modulation level and runtime")
see here a 7.8kW stove fighting against the power ordered by HK2 and how long it takes to satisfy TPO.

## .scv support
as your oekofen generates a daily .csv file with additional values and values other than available in JSON interface, you may pick up these values as well.

Regarding to 'http://ip.of.your.boiler/logfiles/pelletronic/' daily files are named as 'touch_20220120.csv' or sometimes with capital T.

Every day you will get 1440 lines with approx. 60 colums. Start counting with 0. So column0 will be the date and column1 is the time this line has been generated. 
Number of colums and sequence depends on installed options like circular pump, solar pump, # of heating circuits,..

The python script oekofen_fetch_csv.py fetches the csv probably every 2 minutes and picks a colum from last / actual line. This data is sent to influx database with measurement "csv". Please call 'oekofen_fetch_csv.py feedingtime 25'
if you want to have sensorname feedingtime and value from column 25.

## Support
pf@nc-x.com

## Roadmap
clean up existing versions for python2/pyhton3 and old JSON from Oekofen and newer JSON from Touch V4x

## Contributing
open for contributions.

## License
MIT licence

## Project status
working fine for me monitoring 2 same heating stoves having different sofware levels and located in different buildings.
=======
# Oekofen-spy



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

- [ ] [Create](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file) or [upload](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#upload-a-file) files
- [ ] [Add files using the command line](https://docs.gitlab.com/ee/gitlab-basics/add-file.html#add-a-file-using-the-command-line) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://gitlab.com/p3605/oekofen-spy.git
git branch -M main
git push -uf origin main
```

## Integrate with your tools

- [ ] [Set up project integrations](https://gitlab.com/p3605/oekofen-spy/-/settings/integrations)

## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Automatically merge when pipeline succeeds](https://docs.gitlab.com/ee/user/project/merge_requests/merge_when_pipeline_succeeds.html)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/index.html)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing(SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thank you to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README
Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
>>>>>>> 51cb5dc35383b7b08c30627deaebc915af43e524
