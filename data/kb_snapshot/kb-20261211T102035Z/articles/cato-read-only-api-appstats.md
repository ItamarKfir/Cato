## Overview of appStats

The appStats API is based on the Application Analytics screen and provides aggregated network data over a time range by source, destination, application, and so on.

Each query calculates aggregation over different measures (bytes up, bytes down, number of flows, etc…) given a certain aggregation function (sum, max, avg, etc…) and different dimensions (site\_name, user, app, etc…)

Examples of using the appStats query:

* Calculate total/average/max bandwidth of a specific site
* Max number of flows generated to a specific destination
* Top 10 used applications by a certain given host

## Arguments for appStats

These are the arguments that you can pass and define the data that is returned by the query (all fields are mandatory):

* accountIDs
* measures
* filters
* dimension
* sort
* timeframe

### appStats accountIDs Argument

Enter one or more account IDs for the data that the query returns.

This account ID isn't shown in the Cato Management Application, instead it is the number in the URL for the Cato Management Application. For example, the account ID is 26 for the following URL: https://cc.catonetworks.com/#!/26/topology.

### appStats filters Argument

The `filters` argument lets you define the specific data that are included in the query. These are the arguments you can define:

* fieldName - defines the type of field that you want to filter (for more information, see below [appStats Fields](/v1/docs/cato-read-only-api-appstats#appstats-fields))
* operator - defines how to activate the values to filter the data (for more information, see below [appStats filterOperator](/v1/docs/cato-read-only-api-appstats#appstats-filteroperator))
* values - defines the filter value that is used with the operator

The following `filters` syntax is an example of a query that is filtered to show data for a specific application:

```
"filters": [
    {  
        "fieldName": "application",
        "operator": "is",
        "values": [   
            "Slack"
        ]
      }
]
```

### appStats dimensions Argument

Use the `dimensions` argument to group fields with the same values into summary rows.

The following example, groups the fields according to the site names:

```
"dimensions": [
    {
        "fieldName": "site_name"
    }
]
```

### appStats measures Argument

The `measures` argument lets you define the fields you want the query to return and their aggregation type. These are the arguments you can define:

* fieldName - defines the type of field that you want to filter (for more information, see below [appStats Fields](/v1/docs/cato-read-only-api-appstats#appstats-fields))
* aggType - defines the aggregation type (for more information, see below [appStats Aggregation](/v1/docs/cato-read-only-api-appstats#appstats-aggregation))

The following example shows the `measures` syntax for a query that measures the summary of the flows created for the Slack application:

```
"filters": [
    {  
        "fieldName": "application",
        "operator": "is",
        "values": [   
            "Slack"
        ]
      }
]
"measures": [
    {
        "fieldName": "flows_created",
        "aggType": "sum"
    },

]
```

### appStats sort Argument

The `sort` argument defines how the data is sorted.

The following example shows the `sort` syntax for a query that measures the summary of the flows created for the Slack application. It then sorts the data in descending order of flows created:

```
"filters": [
    {  
        "fieldName": "application",
        "operator": "is",
        "values": [   
            "Slack"
        ]
      }
]
"measures": [
    {
        "fieldName": "flows_created",
        "aggType": "sum"
    },

]
"sort": [
    {
        "fieldName": "flows_created",
        "order": "dec"
    },

]
```

### appStarts timeframe Argument

Defines the `timeframe` of the query.

```
"timeFrame": "last.P2D"
```

## Sample appStats Query

This is an example of using the appStats API query to retrun the sum of created flows for the Slack application for each site over the time period of the last two days. The data is sorted in descending order for the top five sites.

**Sample Query**

```
query appStats($accountID: ID!, $measures: [Measure], $dimensions: [Dimension], $filters: [AppStatsFilter!], $sort: [AppStatsSort!], $timeFrame: TimeFrame!, $limit: Int, $from: Int) {
  appStats(
    accountID: $accountID
    timeFrame: $timeFrame
    measures: $measures
    dimensions: $dimensions
    filters: $filters
    sort: $sort
  ) {
    id
    records(limit: $limit, from: $from) {
      fieldsUnitTypes
      fieldsMap
      trends
   
    }
  }
}
```

**Variable Values**

```
{
  "accountID": "1234",
  "dimensions": [
    {
      "fieldName": "site_name"
    }
  ],
  "measures": [
    {
      "fieldName": "flows_created",
      "aggType": "sum"
    },
  ],
"filters": [
    {  
        "fieldName": "application",
        "operator": "is",
        "values": [   
            "Slack"
        ]
      }
]
  "sort": [
    {
      "fieldName": "flows_created",
      "order": "desc"
    }
  ],
  "timeFrame": "last.P2D",
  "limit": 5,
  "from": 0
}
```

**Sample AppStats Output**

```
{
   "data": {
     "appStats": {
       "id": "1234",
       "records": [
         {
           "fieldsMap": {
             "flows_created": "116660",
             "site_name": "Sample Socket"
           }
         },
         {
           "fieldsMap": {
             "flows_created": "105655",
             "site_name": " Sample Socket 2"
           }
         }
       ]
     }
   }
 } 
```

## appStats Fields

This is a description of the fields in the appStats queries.

| Item | Description |
| --- | --- |
| application | cloud application name |
| new\_app | new cloud application identifier |
| discovered\_app | total number of apps used |
| traffic | the total sum of upstream and downstream data in bytes |
| upstream | data uploaded to cloud applications |
| downstream | data downloaded from cloud applications |
| risk\_score | the application risk score assigned by Cato |
| risk\_level | the risk level of the application |
| sanctioned | cloud applications approved for use and managed by the organization |
| hq\_location | the country in which the registered application headquarters is located |
| is\_cloud\_app | indicates whether the application is considered cloud app/SaaS app |
| category | the cloud application category |
| description | description of the category |
| ip | IP of the host or SDP Client |
| subnet | name of the subnet |
| domain | SSL SNI, HTTP host name, DNS name, or destination IP |
| dest\_ip | server IP address (only relevant for WAN connections) |
| src\_site\_id | unique internal Cato ID for the site |
| src\_site\_name | source site or SDP user |
| site\_country | country where the site is located |
| site\_state | state where the site is located |
| vpn\_user\_id | unique internal Cato ID for the SDP user |
| flows\_created | Number of connections created |
| dest\_site | destination site or SDP user ID (proto) |
| dest\_is\_site\_or\_vpn | destination site or SDP user |
| dest\_site\_id | destination site or SDP user ID (DB) |
| dest\_site\_name | destination site or SDP username |
| traffic\_direction | traffic direction |
| device\_name | PC or device name |
| ad\_name | Active Directory name |
| src\_ip | IP for host or SDP Client |
| socket\_interface | name for Socket interface |
| src\_is\_site\_or\_vpn | traffic is site or SDP Client |

## appStats Aggregation

These are the values for the appStats `aggType`:

* sum
* count
* count\_distinct
* distinct
* avg
* max
* min
* any

## appStats filterOperator

These are the values for the appStats filterOperator:

* is
* is\_not
* in
* not\_in
* exists
* not\_exists
* between
* not\_between
* gt
* gte
* lt
* lte